import frappe
from frappe import _

class ElectronicInvoiceIntegration:
	"""Main application class for Electronic Invoice Integration"""
	
	def __init__(self):
		pass

	def fetch_invoices_from_endpoint(self, endpoint_name):
		"""
		Fetch electronic invoices from configured endpoint
		
		Args:
			endpoint_name (str): Name of the configured endpoint
			
		Returns:
			list: List of fetched invoices
		"""
		try:
			endpoint_doc = frappe.get_doc("Electronic Invoice Endpoint Configuration", endpoint_name)
			if not endpoint_doc.is_active:
				frappe.throw(_("Endpoint {0} is not active").format(endpoint_name))
			
			# Fetch invoices based on standard type
			if endpoint_doc.standard_type == "PEPPOL BIS 3.0":
				return self._fetch_peppol_invoices(endpoint_doc)
			elif endpoint_doc.standard_type == "UBL 2.1":
				return self._fetch_ubl_invoices(endpoint_doc)
			else:
				return self._fetch_custom_invoices(endpoint_doc)
				
		except Exception as e:
			frappe.log_error(f"Error fetching invoices from {endpoint_name}: {str(e)}")
			return []
	
	def _fetch_peppol_invoices(self, endpoint_doc):
		"""Fetch PEPPOL BIS 3.0 invoices"""
		# Implementation for PEPPOL invoice fetching
		pass
	
	def _fetch_ubl_invoices(self, endpoint_doc):
		"""Fetch UBL 2.1 invoices"""
		# Implementation for UBL invoice fetching
		pass
	
	def _fetch_custom_invoices(self, endpoint_doc):
		"""Fetch custom format invoices"""
		# Implementation for custom invoice fetching
		pass
	
	def process_electronic_invoice(self, invoice_data, endpoint_doc):
		"""
		Process electronic invoice data and create matching records
		
		Args:
			invoice_data (dict): Parsed invoice data
			endpoint_doc: Endpoint configuration document
			
		Returns:
			str: Created Electronic Invoice document name
		"""
		try:
			# Create Electronic Invoice document
			invoice_doc = frappe.new_doc("Electronic Invoice")
			invoice_doc.invoice_number = invoice_data.get("invoice_number")
			invoice_doc.invoice_date = invoice_data.get("invoice_date")
			invoice_doc.vendor_name = invoice_data.get("vendor_name")
			invoice_doc.total_amount = invoice_data.get("total_amount")
			invoice_doc.currency = invoice_data.get("currency")
			invoice_doc.endpoint_configuration = endpoint_doc.name
			invoice_doc.status = "Pending Review"
			invoice_doc.invoice_data = frappe.json.dumps(invoice_data)
			
			# Process line items
			for item_data in invoice_data.get("items", []):
				invoice_doc.append("items", {
					"item_description": item_data.get("description"),
					"quantity": item_data.get("quantity"),
					"unit_price": item_data.get("unit_price"),
					"total_amount": item_data.get("total_amount"),
					"item_code": item_data.get("item_code"),
					"vendor_item_code": item_data.get("vendor_item_code")
				})
			
			invoice_doc.insert()
			return invoice_doc.name
			
		except Exception as e:
			frappe.log_error(f"Error processing electronic invoice: {str(e)}")
			raise e
	
	def match_invoice_to_erpnext(self, electronic_invoice_name):
		"""
		Match electronic invoice to existing ERPNext records
		
		Args:
			electronic_invoice_name (str): Name of the electronic invoice
			
		Returns:
			dict: Matching results
		"""
		try:
			electronic_invoice = frappe.get_doc("Electronic Invoice", electronic_invoice_name)
			
			# Match vendor
			vendor_match = self._match_vendor(electronic_invoice.vendor_name)
			
			# Match items
			item_matches = []
			for item in electronic_invoice.items:
				item_match = self._match_item(item, electronic_invoice.vendor_name)
				item_matches.append(item_match)
			
			return {
				"vendor_match": vendor_match,
				"item_matches": item_matches,
				"match_confidence": self._calculate_match_confidence(vendor_match, item_matches)
			}
			
		except Exception as e:
			frappe.log_error(f"Error matching electronic invoice: {str(e)}")
			return {}
	
	def _match_vendor(self, vendor_name):
		"""Match vendor to existing ERPNext supplier"""
		vendor_match = frappe.db.get_value("Supplier", 
			{"name": ["like", f"%{vendor_name}%"]}, "name")
		
		if not vendor_match:
			# Try fuzzy matching
			vendors = frappe.get_all("Supplier", fields=["name", "supplier_name"])
			for vendor in vendors:
				similarity = self._calculate_similarity(vendor_name, vendor.supplier_name)
				if similarity > 0.8:
					vendor_match = vendor.name
					break
		
		return {
			"matched_supplier": vendor_match,
			"confidence": 1.0 if vendor_match else 0.0,
			"suggested_action": "create_new" if not vendor_match else "use_existing"
		}
	
	def _match_item(self, item, vendor_name):
		"""Match item to existing ERPNext item"""
		# Try exact code match first
		if item.item_code:
			item_match = frappe.db.get_value("Item", {"item_code": item.item_code}, "name")
			if item_match:
				return self._create_item_match_result(item_match, 1.0, "code_match")
		
		# Try vendor item code
		vendor_item_match = frappe.db.get_value("Item Supplier", 
			{"supplier": vendor_name, "supplier_part_no": item.vendor_item_code}, "parent")
		
		if vendor_item_match:
			return self._create_item_match_result(vendor_item_match, 0.9, "vendor_code_match")
		
		# Try description matching
		items = frappe.get_all("Item", filters={"disabled": 0}, fields=["name", "item_name", "description"])
		best_match = None
		best_similarity = 0
		
		for item_record in items:
			similarity1 = self._calculate_similarity(item.item_description, item_record.item_name)
			similarity2 = self._calculate_similarity(item.item_description, item_record.description)
			max_similarity = max(similarity1, similarity2)
			
			if max_similarity > best_similarity and max_similarity > 0.7:
				best_similarity = max_similarity
				best_match = item_record.name
		
		if best_match:
			return self._create_item_match_result(best_match, best_similarity, "description_match")
		
		# No match found
		return self._create_item_match_result(None, 0.0, "no_match")
	
	def _create_item_match_result(self, item_name, confidence, match_type):
		"""Create standardized item match result"""
		result = {
			"matched_item": item_name,
			"confidence": confidence,
			"match_type": match_type,
			"suggested_action": "create_new" if not item_name else "use_existing"
		}
		
		if item_name:
			item_doc = frappe.get_doc("Item", item_name)
			result["item_details"] = {
				"item_name": item_doc.item_name,
				"default_uom": item_doc.stock_uom,
				"valuation_rate": item_doc.valuation_rate
			}
		
		return result
	
	def _calculate_similarity(self, text1, text2):
		"""Calculate text similarity using simple algorithm"""
		if not text1 or not text2:
			return 0.0
		
		# Simple similarity calculation
		words1 = set(text1.lower().split())
		words2 = set(text2.lower().split())
		
		if not words1 or not words2:
			return 0.0
		
		common_words = words1.intersection(words2)
		union_words = words1.union(words2)
		
		return len(common_words) / len(union_words) if union_words else 0.0
	
	def _calculate_match_confidence(self, vendor_match, item_matches):
		"""Calculate overall matching confidence"""
		vendor_confidence = vendor_match.get("confidence", 0.0)
		
		item_confidences = [item.get("confidence", 0.0) for item in item_matches]
		avg_item_confidence = sum(item_confidences) / len(item_confidences) if item_confidences else 0.0
		
		# Weighted average: 30% vendor, 70% items
		return (vendor_confidence * 0.3) + (avg_item_confidence * 0.7)