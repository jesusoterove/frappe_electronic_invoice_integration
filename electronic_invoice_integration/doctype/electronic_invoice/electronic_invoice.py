import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now, flt

class ElectronicInvoice(Document):
	"""
	Controller for Electronic Invoice DocType
	"""
	
	def validate(self):
		"""Validate electronic invoice data before save"""
		self.validate_total_amount()
		self.validate_invoice_date()
		self.set_default_values()
		
	def validate_total_amount(self):
		"""Validate total amount matches sum of items"""
		if self.items:
			calculated_total = sum(flt(item.total_amount) for item in self.items)
			if abs(flt(self.total_amount) - calculated_total) > 0.01:
				frappe.throw(_("Total amount {0} does not match sum of items {1}").format(
					self.total_amount, calculated_total))
	
	def validate_invoice_date(self):
		"""Validate invoice date logic"""
		if self.invoice_date and self.posting_date:
			if self.posting_date < self.invoice_date:
				frappe.throw(_("Posting date cannot be before invoice date"))
	
	def set_default_values(self):
		"""Set default values for new invoices"""
		if not self.docstatus and not self.posting_date:
			self.posting_date = now().date()
		if not self.docstatus and not self.status:
			self.status = "Pending Review"
	
	def before_submit(self):
		"""Validate before submitting the document"""
		self.validate_vendor_matching()
		self.validate_item_matching()
	
	def validate_vendor_matching(self):
		"""Ensure vendor is matched before submission"""
		if self.vendor_match_status == "Not Matched":
			frappe.throw(_("Vendor must be matched before submitting"))
	
	def validate_item_matching(self):
		"""Validate item matching for all items"""
		for item in self.items:
			if item.match_status == "Not Matched" and not item.create_new_item:
				frappe.throw(_("Item {0} must be matched or marked for creation").format(
					item.item_description))
	
	@frappe.whitelist()
	def process_invoice_matching(self):
		"""
		Process automatic matching for this electronic invoice
		"""
		try:
			from electronic_invoice_integration.electronic_invoice_integration import ElectronicInvoiceIntegration
			
			integration = ElectronicInvoiceIntegration()
			match_results = integration.match_invoice_to_erpnext(self.name)
			
			# Update vendor matching
			if match_results.get("vendor_match"):
				vendor_match = match_results["vendor_match"]
				self.vendor_match_status = "Matched" if vendor_match["matched_supplier"] else "Not Matched"
				self.matched_supplier = vendor_match["matched_supplier"]
				self.match_confidence = vendor_match.get("confidence", 0) * 100
			
			# Update item matching
			if match_results.get("item_matches"):
				for i, item_match in enumerate(match_results["item_matches"]):
					if i < len(self.items):
						item = self.items[i]
						item.match_status = "Matched" if item_match["matched_item"] else "Not Matched"
						item.matched_item = item_match["matched_item"]
						item.match_confidence = item_match.get("confidence", 0) * 100
			
			self.save()
			frappe.msgprint(_("Invoice matching completed successfully"))
			return match_results
			
		except Exception as e:
			frappe.log_error(f"Error processing invoice matching: {str(e)}")
			frappe.throw(_("Error processing invoice matching: {0}").format(str(e)))
	
	@frappe.whitelist()
	def create_supplier(self):
		"""
		Create new supplier from electronic invoice vendor data
		"""
		try:
			supplier_doc = frappe.new_doc("Supplier")
			supplier_doc.supplier_name = self.vendor_name
			supplier_doc.supplier_type = "Company"
			supplier_doc.supplier_group = "All Supplier Groups"
			
			# Parse vendor details if available
			if self.vendor_vat_id:
				supplier_doc.tax_id = self.vendor_vat_id
			
			supplier_doc.insert()
			
			# Update the electronic invoice
			self.matched_supplier = supplier_doc.name
			self.vendor_match_status = "Matched"
			self.save()
			
			frappe.msgprint(_("Supplier created successfully: {0}").format(supplier_doc.name))
			return supplier_doc.name
			
		except Exception as e:
			frappe.log_error(f"Error creating supplier: {str(e)}")
			frappe.throw(_("Error creating supplier: {0}").format(str(e)))
	
	@frappe.whitelist()
	def create_items(self):
		"""
		Create new items for items marked for creation
		"""
		created_items = []
		
		for item in self.items:
			if item.create_new_item and not item.matched_item:
				try:
					item_doc = frappe.new_doc("Item")
					item_doc.item_code = item.suggested_item_name or item.item_description
					item_doc.item_name = item.suggested_item_name or item.item_description
					item_doc.item_group = item.suggested_item_group or "All Item Groups"
					item_doc.stock_uom = item.default_uom or item.uom
					item_doc.valuation_rate = item.valuation_rate or item.unit_price
					
					item_doc.insert()
					
					# Update the electronic invoice item
					item.matched_item = item_doc.name
					item.match_status = "Create New"
					item.item_code = item_doc.name
					
					# Create vendor item mapping
					if item.vendor_item_code:
						supplier_doc = frappe.get_doc("Supplier", self.matched_supplier)
						supplier_doc.append("supplier_items", {
							"supplier_part_no": item.vendor_item_code,
							"item_code": item_doc.item_code,
							"supplier": self.matched_supplier
						})
						supplier_doc.save()
					
					created_items.append(item_doc.name)
					
				except Exception as e:
					frappe.log_error(f"Error creating item {item.item_description}: {str(e)}")
					frappe.throw(_("Error creating item {0}: {1}").format(
						item.item_description, str(e)))
		
		self.save()
		frappe.msgprint(_("Created {0} new items: {1}").format(
			len(created_items), ", ".join(created_items)))
		return created_items
	
	@frappe.whitelist()
	def create_purchase_invoice(self):
		"""
		Create purchase invoice from electronic invoice
		"""
		try:
			if not self.matched_supplier:
				frappe.throw(_("Supplier must be matched before creating purchase invoice"))
			
			# Check if all items are properly matched or will be created
			for item in self.items:
				if not item.matched_item and not item.create_new_item:
					frappe.throw(_("All items must be matched or marked for creation"))
			
			# Create purchase invoice
			pi_doc = frappe.new_doc("Purchase Invoice")
			pi_doc.supplier = self.matched_supplier
			pi_doc.posting_date = self.posting_date or now().date()
			pi_doc.due_date = self.due_date
			pi_doc.bill_no = self.invoice_number
			pi_doc.bill_date = self.invoice_date
			
			# Add items
			for item in self.items:
				# Create item if needed
				if item.create_new_item and not item.matched_item:
					self.create_items()
					# Refresh to get the newly created item
					item.reload()
				
				if item.matched_item:
					pi_doc.append("items", {
						"item_code": item.matched_item,
						"item_name": item.item_name or item.item_description,
						"qty": item.quantity,
						"rate": item.unit_price,
						"amount": item.total_amount,
						"uom": item.uom,
						"stock_qty": item.quantity * flt(item.conversion_factor or 1),
						"conversion_factor": item.conversion_factor or 1
					})
			
			pi_doc.insert()
			self.purchase_invoice = pi_doc.name
			self.status = "Completed"
			self.processed_by = frappe.session.user
			self.processed_on = now()
			self.save()
			
			frappe.msgprint(_("Purchase invoice created successfully: {0}").format(pi_doc.name))
			return pi_doc.name
			
		except Exception as e:
			frappe.log_error(f"Error creating purchase invoice: {str(e)}")
			frappe.throw(_("Error creating purchase invoice: {0}").format(str(e)))