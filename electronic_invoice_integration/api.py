import frappe
from frappe import _
from frappe.utils import flt, now
import json

@frappe.whitelist()
def get_invoice_data(invoice_name):
	"""
	Get electronic invoice data for preview interface
	
	Args:
		invoice_name (str): Name of the electronic invoice
		
	Returns:
		dict: Invoice data with matched information
	"""
	try:
		invoice_doc = frappe.get_doc("Electronic Invoice", invoice_name)
		
		# Get invoice items with matching information
		items_data = []
		for item in invoice_doc.items:
			item_data = {
				"idx": item.idx,
				"item_description": item.item_description,
				"vendor_item_code": item.vendor_item_code,
				"quantity": item.quantity,
				"unit_price": item.unit_price,
				"total_amount": item.total_amount,
				"uom": item.uom,
				"matched_item": item.matched_item,
				"match_status": item.match_status,
				"match_confidence": item.match_confidence,
				"create_new_item": item.create_new_item,
				"suggested_item_name": item.suggested_item_name,
				"suggested_item_group": item.suggested_item_group
			}
			items_data.append(item_data)
		
		return {
			"name": invoice_doc.name,
			"invoice_number": invoice_doc.invoice_number,
			"invoice_date": invoice_doc.invoice_date,
			"vendor_name": invoice_doc.vendor_name,
			"vendor_vat_id": invoice_doc.vendor_vat_id,
			"total_amount": invoice_doc.total_amount,
			"currency": invoice_doc.currency,
			"status": invoice_doc.status,
			"vendor_match_status": invoice_doc.vendor_match_status,
			"matched_supplier": invoice_doc.matched_supplier,
			"match_confidence": invoice_doc.match_confidence,
			"items": items_data
		}
		
	except Exception as e:
		frappe.log_error(f"Error getting invoice data: {str(e)}")
		return {"error": str(e)}

@frappe.whitelist()
def search_suppliers(query):
	"""
	Search suppliers by name
	
	Args:
		query (str): Search query for supplier name
		
	Returns:
		list: List of matching suppliers
	"""
	try:
		if not query or len(query) < 2:
			return []
		
		suppliers = frappe.get_all("Supplier", 
			filters={
				"supplier_name": ["like", f"%{query}%"],
				"disabled": 0
			},
			fields=["name", "supplier_name"],
			order_by="supplier_name",
			limit=10
		)
		
		return suppliers
		
	except Exception as e:
		frappe.log_error(f"Error searching suppliers: {str(e)}")
		return []

@frappe.whitelist()
def search_items(query):
	"""
	Search items by name or description
	
	Args:
		query (str): Search query for item name or description
		
	Returns:
		list: List of matching items
	"""
	try:
		if not query or len(query) < 2:
			return []
		
		items = frappe.get_all("Item", 
			filters={
				"disabled": 0,
				"item_name": ["like", f"%{query}%"]
			},
			fields=["name", "item_code", "item_name", "description", "stock_uom"],
			order_by="item_name",
			limit=10
		)
		
		return items
		
	except Exception as e:
		frappe.log_error(f"Error searching items: {str(e)}")
		return []

@frappe.whitelist()
def process_invoice_import(invoice_name, auto_create_items=False, auto_create_prices=False, require_approval=True):
	"""
	Process electronic invoice import with matching and creation
	
	Args:
		invoice_name (str): Name of the electronic invoice
		auto_create_items (bool): Auto-create new items
		auto_create_prices (bool): Auto-create price records
		require_approval (bool): Require manual approval
		
	Returns:
		dict: Processing results
	"""
	try:
		invoice_doc = frappe.get_doc("Electronic Invoice", invoice_name)
		
		# Update processing options
		invoice_doc.bulk_processing = True
		
		results = {
			"supplier_created": False,
			"items_created": [],
			"purchase_invoice_created": None,
			"errors": []
		}
		
		# Create supplier if not matched
		if invoice_doc.vendor_match_status == "Not Matched":
			try:
				supplier_name = invoice_doc.create_supplier()
				results["supplier_created"] = True
				results["supplier_name"] = supplier_name
			except Exception as e:
				results["errors"].append(f"Error creating supplier: {str(e)}")
		
		# Create items if needed
		if auto_create_items:
			try:
				for item in invoice_doc.items:
					if item.create_new_item and not item.matched_item:
						# Set default values for new items
						if not item.suggested_item_name:
							item.suggested_item_name = item.item_description
						if not item.suggested_item_group:
							item.suggested_item_group = "All Item Groups"
						if not item.default_uom:
							item.default_uom = item.uom
				
				invoice_doc.save()
				created_items = invoice_doc.create_items()
				results["items_created"] = created_items
				
			except Exception as e:
				results["errors"].append(f"Error creating items: {str(e)}")
		
		# Create purchase invoice
		if not require_approval or invoice_doc.match_confidence >= 80:
			try:
				pi_name = invoice_doc.create_purchase_invoice()
				results["purchase_invoice_created"] = pi_name
			except Exception as e:
				results["errors"].append(f"Error creating purchase invoice: {str(e)}")
		
		# Update status
		if results["purchase_invoice_created"]:
			invoice_doc.status = "Completed"
		elif results["errors"]:
			invoice_doc.status = "Error"
		else:
			invoice_doc.status = "Approved"
		
		invoice_doc.processed_by = frappe.session.user
		invoice_doc.processed_on = now()
		invoice_doc.save()
		
		return {
			"success": True,
			"results": results
		}
		
	except Exception as e:
		frappe.log_error(f"Error processing invoice import: {str(e)}")
		return {
			"success": False,
			"error": str(e)
		}

@frappe.whitelist()
def export_invoice_data(invoice_names):
	"""
	Export electronic invoice data to Excel
	
	Args:
		invoice_names (list): List of invoice document names
		
	Returns:
		dict: File URL for download
	"""
	try:
		import pandas as pd
		
		data_rows = []
		
		for invoice_name in invoice_names:
			invoice_doc = frappe.get_doc("Electronic Invoice", invoice_name)
			
			for item in invoice_doc.items:
				row = {
					"Invoice Name": invoice_doc.name,
					"Invoice Number": invoice_doc.invoice_number,
					"Invoice Date": invoice_doc.invoice_date,
					"Vendor Name": invoice_doc.vendor_name,
					"Vendor VAT ID": invoice_doc.vendor_vat_id,
					"Total Amount": invoice_doc.total_amount,
					"Currency": invoice_doc.currency,
					"Status": invoice_doc.status,
					"Item Description": item.item_description,
					"Vendor Item Code": item.vendor_item_code,
					"Quantity": item.quantity,
					"Unit Price": item.unit_price,
					"Total Amount": item.total_amount,
					"UOM": item.uom,
					"Match Status": item.match_status,
					"Matched Item": item.matched_item,
					"Match Confidence": item.match_confidence,
					"Create New Item": "Yes" if item.create_new_item else "No"
				}
				data_rows.append(row)
		
		# Create DataFrame and export to Excel
		df = pd.DataFrame(data_rows)
		
		# Generate filename with timestamp
		timestamp = frappe.utils.now().strftime("%Y%m%d_%H%M%S")
		filename = f"electronic_invoices_export_{timestamp}.xlsx"
		
		# Save to private files
		filepath = frappe.utils.get_site_path("private", "files", filename)
		df.to_excel(filepath, index=False)
		
		# Create file record
		file_doc = frappe.new_doc("File")
		file_doc.file_name = filename
		file_doc.file_path = filepath
		file_doc.is_private = 1
		file_doc.folder = "Home/Private Files"
		file_doc.insert()
		
		return {
			"file_url": file_doc.file_url,
			"file_name": filename
		}
		
	except Exception as e:
		frappe.log_error(f"Error exporting invoice data: {str(e)}")
		return {"error": str(e)}

@frappe.whitelist()
def get_dashboard_stats():
	"""
	Get dashboard statistics for electronic invoices
	
	Returns:
		dict: Dashboard statistics
	"""
	try:
		# Get counts by status
		status_counts = frappe.get_all("Electronic Invoice", 
			fields=["status", "count(name) as count"],
			group_by="status"
		)
		
		# Get recent activity
		recent_invoices = frappe.get_all("Electronic Invoice", 
			fields=["name", "invoice_number", "vendor_name", "status", "modified"],
			order_by="modified desc",
			limit=10
		)
		
		# Get monthly processing stats
		monthly_stats = frappe.get_all("Electronic Invoice",
			fields=["DATE(modified) as date", "count(name) as count"],
			filters={"status": ["in", ["Completed", "Approved"]]},
			group_by="DATE(modified)",
			order_by="date desc",
			limit=30
		)
		
		# Calculate total processing time
		processing_times = frappe.get_all("Electronic Invoice",
			fields=["TIMESTAMPDIFF(HOUR, modified, processed_on) as processing_time"],
			filters={
				"status": "Completed",
				"processed_on": ["is", "set"]
			},
			limit=100
		)
		
		avg_processing_time = 0
		if processing_times:
			valid_times = [pt["processing_time"] for pt in processing_times if pt["processing_time"] and pt["processing_time"] > 0]
			avg_processing_time = sum(valid_times) / len(valid_times) if valid_times else 0
		
		return {
			"status_counts": {status["status"]: status["count"] for status in status_counts},
			"recent_invoices": recent_invoices,
			"monthly_stats": monthly_stats,
			"average_processing_time": round(avg_processing_time, 2),
			"total_invoices": sum(status["count"] for status in status_counts),
			"completion_rate": (status_counts[-1:] + [{"count": 0}])[0]["count"] / sum(status["count"] for status in status_counts) * 100 if status_counts else 0
		}
		
	except Exception as e:
		frappe.log_error(f"Error getting dashboard stats: {str(e)}")
		return {}

@frappe.whitelist()
def validate_vendor_match(invoice_name, supplier_name):
	"""
	Validate and update vendor matching for an invoice
	
	Args:
		invoice_name (str): Name of the electronic invoice
		supplier_name (str): Name of the supplier to match
		
	Returns:
		dict: Validation results
	"""
	try:
		invoice_doc = frappe.get_doc("Electronic Invoice", invoice_name)
		
		# Validate supplier exists
		if not frappe.db.exists("Supplier", supplier_name):
			return {"success": False, "error": "Supplier not found"}
		
		# Update invoice with matched supplier
		invoice_doc.matched_supplier = supplier_name
		invoice_doc.vendor_match_status = "Matched"
		
		# Update match confidence based on similarity
		vendor_doc = frappe.get_doc("Supplier", supplier_name)
		similarity = frappe.utils.jinja.jinja_env.globals["levenshtein"](
			invoice_doc.vendor_name.lower(), 
			vendor_doc.supplier_name.lower()
		)
		
		invoice_doc.match_confidence = max(50, 100 - (similarity * 10))
		invoice_doc.save()
		
		return {
			"success": True,
			"matched_supplier": supplier_name,
			"confidence": invoice_doc.match_confidence
		}
		
	except Exception as e:
		frappe.log_error(f"Error validating vendor match: {str(e)}")
		return {"success": False, "error": str(e)}

@frappe.whitelist()
def validate_item_match(invoice_item_idx, item_name):
	"""
	Validate and update item matching for an invoice item
	
	Args:
		invoice_item_idx (int): Index of the invoice item
		item_name (str): Name of the item to match
		
	Returns:
		dict: Validation results
	"""
	try:
		# Validate item exists
		if not frappe.db.exists("Item", item_name):
			return {"success": False, "error": "Item not found"}
		
		item_doc = frappe.get_doc("Item", item_name)
		
		# Return item details for display
		return {
			"success": True,
			"item_details": {
				"name": item_doc.name,
				"item_code": item_doc.item_code,
				"item_name": item_doc.item_name,
				"stock_uom": item_doc.stock_uom,
				"valuation_rate": item_doc.valuation_rate
			}
		}
		
	except Exception as e:
		frappe.log_error(f"Error validating item match: {str(e)}")
		return {"success": False, "error": str(e)}