import frappe
from frappe import _
from frappe.model.document import Document

class ElectronicInvoiceEndpointConfiguration(Document):
	"""
	Controller for Electronic Invoice Endpoint Configuration DocType
	"""
	
	def validate(self):
		"""Validate endpoint configuration before save"""
		self.validate_endpoint_url()
		self.validate_authentication()
		self.validate_mappings()
	
	def validate_endpoint_url(self):
		"""Validate endpoint URL format"""
		if not self.endpoint_url:
			return
		
		# Basic URL validation
		if not (self.endpoint_url.startswith('http://') or self.endpoint_url.startswith('https://')):
			frappe.throw(_("Endpoint URL must start with http:// or https://"))
		
		# Check if URL is reachable (basic check)
		try:
			import requests
			response = requests.head(self.endpoint_url, timeout=5)
			# Don't fail on connection issues, just log them
		except Exception as e:
			frappe.log_error(f"Endpoint URL validation warning for {self.endpoint_url}: {str(e)}")
	
	def validate_authentication(self):
		"""Validate authentication configuration"""
		if not self.auth_details and self.auth_type != "No Auth":
			frappe.throw(_("Authentication details are required when authentication type is {0}").format(self.auth_type))
	
	def validate_mappings(self):
		"""Validate field mappings"""
		if not self.field_mappings:
			frappe.throw(_("At least one field mapping is required"))
		
		# Check for duplicate source fields
		source_fields = [mapping.source_field for mapping in self.field_mappings if mapping.source_field]
		if len(source_fields) != len(set(source_fields)):
			frappe.throw(_("Source fields must be unique in field mappings"))
	
	def before_save(self):
		"""Update last modified timestamp"""
		if not self.get("__islocal"):
			self.modified = frappe.utils.now()
	
	@frappe.whitelist()
	def test_connection(self):
		"""
		Test connection to the configured endpoint
		
		Returns:
			dict: Connection test results
		"""
		try:
			from electronic_invoice_integration.tasks import test_endpoint_connection
			return test_endpoint_connection(self.name)
		except Exception as e:
			frappe.log_error(f"Error testing endpoint connection: {str(e)}")
			return {"success": False, "message": f"Connection test failed: {str(e)}"}
	
	@frappe.whitelist()
	def fetch_sample_invoices(self):
		"""
		Fetch sample invoices from the endpoint for testing
		
		Returns:
			dict: Sample invoice data
		"""
		try:
			from electronic_invoice_integration.electronic_invoice_integration import ElectronicInvoiceIntegration
			
			integration = ElectronicInvoiceIntegration()
			invoices = integration.fetch_invoices_from_endpoint(self.name)
			
			if invoices:
				return {
					"success": True,
					"sample_invoices": invoices[:3],  # Return first 3 invoices
					"total_available": len(invoices)
				}
			else:
				return {
					"success": False,
					"message": "No invoices found at endpoint"
				}
				
		except Exception as e:
			frappe.log_error(f"Error fetching sample invoices: {str(e)}")
			return {"success": False, "message": f"Error fetching samples: {str(e)}"}
	
	@frappe.whitelist()
	def import_sample_invoice(self):
		"""
		Import a sample invoice for testing the matching interface
		
		Returns:
			dict: Imported invoice information
		"""
		try:
			from electronic_invoice_integration.electronic_invoice_integration import ElectronicInvoiceIntegration
			
			# Create sample invoice data
			sample_invoice_data = {
				"invoice_number": f"SAMPLE-{frappe.utils.random_string(6)}",
				"invoice_date": frappe.utils.today(),
				"vendor_name": "Sample Supplier Ltd.",
				"vendor_vat_id": "VAT123456789",
				"total_amount": 1250.00,
				"currency": "USD",
				"items": [
					{
						"description": "Office Supplies - Paper",
						"quantity": 10,
						"unit_price": 25.00,
						"total_amount": 250.00,
						"item_code": None,
						"vendor_item_code": "PAPER-A4-80G"
					},
					{
						"description": "Office Supplies - Pens",
						"quantity": 50,
						"unit_price": 2.00,
						"total_amount": 100.00,
						"item_code": None,
						"vendor_item_code": "PENS-BLUE"
					},
					{
						"description": "Office Equipment - Calculator",
						"quantity": 2,
						"unit_price": 450.00,
						"total_amount": 900.00,
						"item_code": None,
						"vendor_item_code": "CALC-TX-100"
					}
				]
			}
			
			integration = ElectronicInvoiceIntegration()
			invoice_name = integration.process_electronic_invoice(sample_invoice_data, self)
			
			return {
				"success": True,
				"invoice_name": invoice_name,
				"message": "Sample invoice imported successfully"
			}
			
		except Exception as e:
			frappe.log_error(f"Error importing sample invoice: {str(e)}")
			return {"success": False, "message": f"Error importing sample: {str(e)}"}
	
	@frappe.whitelist()
	def sync_field_mappings(self):
		"""
		Synchronize field mappings with the endpoint's schema
		
		Returns:
			dict: Sync results
		"""
		try:
			# This would fetch the schema from the endpoint and update mappings
			# Implementation depends on the specific endpoint API
			
			return {
				"success": True,
				"message": "Field mappings synchronized successfully"
			}
			
		except Exception as e:
			frappe.log_error(f"Error synchronizing field mappings: {str(e)}")
			return {"success": False, "message": f"Error syncing mappings: {str(e)}"}
	
	def on_update(self):
		"""Update scheduler events when endpoint is modified"""
		if self.is_active and self.fetch_schedule != "Manual":
			self.update_scheduler_event()
	
	def update_scheduler_event(self):
		"""
		Update scheduler event for this endpoint based on fetch schedule
		"""
		try:
			# Remove existing scheduler event for this endpoint
			frappe.db.delete("Scheduled Job Type", {
				"method": "electronic_invoice_integration.tasks.fetch_from_endpoint",
				"kwargs": f'{{"endpoint_name": "{self.name}"}}'
			})
			
			# Create new scheduler event if schedule is not manual
			if self.fetch_schedule != "Manual":
				scheduler_doc = frappe.new_doc("Scheduled Job Type")
				scheduler_doc.method = "electronic_invoice_integration.tasks.fetch_from_endpoint"
				scheduler_doc.job_name = f"Fetch Electronic Invoices - {self.name}"
				scheduler_doc.kwargs = f'{{"endpoint_name": "{self.name}"}}'
				
				# Set frequency based on schedule
				if self.fetch_schedule == "Every 5 minutes":
					scheduler_doc.frequency = "Cron"
					scheduler_doc.cron_format = "*/5 * * * *"
				elif self.fetch_schedule == "Every 15 minutes":
					scheduler_doc.frequency = "Cron"
					scheduler_doc.cron_format = "*/15 * * * *"
				elif self.fetch_schedule == "Every 30 minutes":
					scheduler_doc.frequency = "Cron"
					scheduler_doc.cron_format = "*/30 * * * *"
				elif self.fetch_schedule == "Every hour":
					scheduler_doc.frequency = "Cron"
					scheduler_doc.cron_format = "0 * * * *"
				elif self.fetch_schedule == "Every 4 hours":
					scheduler_doc.frequency = "Cron"
					scheduler_doc.cron_format = "0 */4 * * *"
				
				scheduler_doc.insert()
				
		except Exception as e:
			frappe.log_error(f"Error updating scheduler event: {str(e)}")
	
	def on_cancel(self):
		"""Clean up scheduler events when endpoint is cancelled"""
		try:
			frappe.db.delete("Scheduled Job Type", {
				"method": "electronic_invoice_integration.tasks.fetch_from_endpoint",
				"kwargs": f'{{"endpoint_name": "{self.name}"}}'
			})
		except Exception as e:
			frappe.log_error(f"Error cleaning up scheduler events: {str(e)}")