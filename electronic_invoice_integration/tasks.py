import frappe
from frappe import _
from frappe.utils import now, add_minutes, add_hours

def fetch_electronic_invoices():
	"""
	Scheduled task to fetch electronic invoices from all configured endpoints
	"""
	try:
		# Get all active endpoint configurations
		active_endpoints = frappe.get_all("Electronic Invoice Endpoint Configuration", 
			filters={"is_active": 1}, fields=["name", "fetch_schedule"])
		
		for endpoint in active_endpoints:
			try:
				# Skip manual endpoints in scheduled runs
				if endpoint.get("fetch_schedule") == "Manual":
					continue
				
				fetch_from_endpoint(endpoint.name)
				frappe.log_info(f"Successfully fetched invoices from endpoint: {endpoint.name}")
				
			except Exception as e:
				frappe.log_error(f"Error fetching invoices from {endpoint.name}: {str(e)}")
				# Continue with next endpoint even if one fails
		
	except Exception as e:
		frappe.log_error(f"Error in scheduled invoice fetch: {str(e)}")

def fetch_from_endpoint(endpoint_name):
	"""
	Fetch electronic invoices from a specific endpoint
	
	Args:
		endpoint_name (str): Name of the endpoint configuration
	"""
	try:
		from electronic_invoice_integration.electronic_invoice_integration import ElectronicInvoiceIntegration
		
		integration = ElectronicInvoiceIntegration()
		
		# Fetch invoices from the endpoint
		invoices = integration.fetch_invoices_from_endpoint(endpoint_name)
		
		if invoices:
			endpoint_doc = frappe.get_doc("Electronic Invoice Endpoint Configuration", endpoint_name)
			
			for invoice_data in invoices:
				try:
					# Process each invoice
					invoice_name = integration.process_electronic_invoice(invoice_data, endpoint_doc)
					
					# Auto-process if configured
					if endpoint_doc.auto_process:
						auto_process_invoice(invoice_name, endpoint_doc)
					
				except Exception as e:
					frappe.log_error(f"Error processing individual invoice from {endpoint_name}: {str(e)}")
					continue
		else:
			frappe.log_info(f"No new invoices found from endpoint: {endpoint_name}")
			
	except Exception as e:
		frappe.log_error(f"Error fetching from endpoint {endpoint_name}: {str(e)}")
		raise e

def auto_process_invoice(invoice_name, endpoint_doc):
	"""
	Auto-process an electronic invoice based on configuration
	
	Args:
		invoice_name (str): Name of the electronic invoice
		endpoint_doc: Endpoint configuration document
	"""
	try:
		invoice_doc = frappe.get_doc("Electronic Invoice", invoice_name)
		
		# Perform automatic matching
		invoice_doc.process_invoice_matching()
		
		# Auto-create supplier if needed
		if invoice_doc.vendor_match_status == "Not Matched":
			invoice_doc.create_supplier()
		
		# Auto-create items if needed
		for item in invoice_doc.items:
			if item.create_new_item:
				# Auto-create item with default settings
				if not item.suggested_item_group:
					# Set default item group based on vendor or configuration
					item.suggested_item_group = "All Item Groups"
				if not item.default_uom:
					item.default_uom = "Nos"
		
		invoice_doc.save()
		
		# Create purchase invoice if high confidence match
		if invoice_doc.match_confidence and invoice_doc.match_confidence >= 80:
			invoice_doc.create_purchase_invoice()
		
	except Exception as e:
		frappe.log_error(f"Error auto-processing invoice {invoice_name}: {str(e)}")

def daily_invoice_cleanup():
	"""
	Daily cleanup task for electronic invoices
	"""
	try:
		# Archive old processed invoices (older than 90 days)
		old_invoices = frappe.get_all("Electronic Invoice", 
			filters={
				"status": "Completed",
				"modified": ["<", frappe.utils.add_days(now(), -90)]
			},
			fields=["name"]
		)
		
		for invoice in old_invoices:
			try:
				invoice_doc = frappe.get_doc("Electronic Invoice", invoice.name)
				# Add to archive (you can implement your own archiving logic)
				invoice_doc.status = "Archived"
				invoice_doc.save()
				
			except Exception as e:
				frappe.log_error(f"Error archiving old invoice {invoice.name}: {str(e)}")
		
		# Clean up failed endpoint fetches
		cleanup_failed_fetches()
		
		frappe.log_info("Daily invoice cleanup completed")
		
	except Exception as e:
		frappe.log_error(f"Error in daily invoice cleanup: {str(e)}")

def cleanup_failed_fetches():
	"""
	Clean up failed endpoint fetch attempts
	"""
	try:
		# This is a placeholder for cleaning up failed fetch attempts
		# You can implement retry logic or error logging here
		
		frappe.log_info("Failed fetch cleanup completed")
		
	except Exception as e:
		frappe.log_error(f"Error in failed fetch cleanup: {str(e)}")

@frappe.whitelist()
def test_endpoint_connection(endpoint_name):
	"""
	Test connection to an electronic invoice endpoint
	
	Args:
		endpoint_name (str): Name of the endpoint configuration
	"""
	try:
		endpoint_doc = frappe.get_doc("Electronic Invoice Endpoint Configuration", endpoint_name)
		
		# Basic connectivity test (implementation depends on your specific needs)
		import requests
		
		headers = {"User-Agent": "Electronic Invoice Integration/1.0"}
		
		# Add authentication if configured
		if endpoint_doc.auth_details:
			for auth_detail in endpoint_doc.auth_details:
				if auth_detail.auth_parameter.lower() in ["authorization", "x-api-key"]:
					headers[auth_detail.auth_parameter] = auth_detail.parameter_value
		
		response = requests.get(
			endpoint_doc.endpoint_url, 
			headers=headers, 
			timeout=endpoint_doc.timeout
		)
		
		if response.status_code == 200:
			return {"success": True, "message": "Connection successful"}
		else:
			return {"success": False, "message": f"Connection failed with status {response.status_code}"}
			
	except requests.exceptions.RequestException as e:
		return {"success": False, "message": f"Connection error: {str(e)}"}
	except Exception as e:
		frappe.log_error(f"Error testing endpoint connection: {str(e)}")
		return {"success": False, "message": f"Test failed: {str(e)}"}

@frappe.whitelist()
def bulk_process_invoices(invoice_names, action):
	"""
	Bulk process multiple electronic invoices
	
	Args:
		invoice_names (list): List of invoice document names
		action (str): Action to perform (match, create_suppliers, create_items, create_purchase_invoices)
	"""
	try:
		results = []
		
		for invoice_name in invoice_names:
			try:
				invoice_doc = frappe.get_doc("Electronic Invoice", invoice_name)
				
				if action == "match":
					invoice_doc.process_invoice_matching()
					result = {"invoice": invoice_name, "status": "success", "message": "Matching completed"}
				
				elif action == "create_suppliers":
					if invoice_doc.vendor_match_status == "Not Matched":
						invoice_doc.create_supplier()
						result = {"invoice": invoice_name, "status": "success", "message": "Supplier created"}
					else:
						result = {"invoice": invoice_name, "status": "skipped", "message": "Supplier already matched"}
				
				elif action == "create_items":
					created_items = invoice_doc.create_items()
					result = {"invoice": invoice_name, "status": "success", "message": f"Created {len(created_items)} items"}
				
				elif action == "create_purchase_invoices":
					pi_name = invoice_doc.create_purchase_invoice()
					result = {"invoice": invoice_name, "status": "success", "message": f"Purchase invoice created: {pi_name}"}
				
				else:
					result = {"invoice": invoice_name, "status": "error", "message": f"Unknown action: {action}"}
				
			except Exception as e:
				frappe.log_error(f"Error processing invoice {invoice_name}: {str(e)}")
				result = {"invoice": invoice_name, "status": "error", "message": str(e)}
			
			results.append(result)
		
		# Return summary
		success_count = len([r for r in results if r["status"] == "success"])
		error_count = len([r for r in results if r["status"] == "error"])
		skipped_count = len([r for r in results if r["status"] == "skipped"])
		
		return {
			"summary": {
				"total": len(invoice_names),
				"success": success_count,
				"errors": error_count,
				"skipped": skipped_count
			},
			"details": results
		}
		
	except Exception as e:
		frappe.log_error(f"Error in bulk processing: {str(e)}")
		return {"error": str(e)}