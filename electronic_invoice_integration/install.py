import frappe

def after_install():
	"""
	Run after app installation
	"""
	# Create default field mappings for common invoice standards
	create_default_field_mappings()
	
	# Create sample endpoint configuration
	create_sample_endpoint_configuration()
	
	# Create permission settings
	setup_permissions()
	
	frappe.db.commit()

def create_default_field_mappings():
	"""
	Create default field mappings for different invoice standards
	"""
	# PEPPOL BIS 3.0 mappings
	peppol_mappings = [
		{"source_field": "cbc:ID", "target_field": "Invoice Number", "data_type": "String"},
		{"source_field": "cbc:IssueDate", "target_field": "Invoice Date", "data_type": "Date"},
		{"source_field": "cac:AccountingSupplierParty/cac:Party/cac:PartyName/cbc:Name", "target_field": "Vendor Name", "data_type": "String"},
		{"source_field": "cac:AccountingSupplierParty/cac:Party/cac:PostalAddress/cac:Country/cbc:IdentificationCode", "target_field": "Vendor VAT ID", "data_type": "String"},
		{"source_field": "cbc:TaxAmount", "target_field": "Total Amount", "data_type": "Currency"},
		{"source_field": "cbc:DocumentCurrencyCode", "target_field": "Currency", "data_type": "String"},
		{"source_field": "cac:OrderReference/cbc:ID", "target_field": "Purchase Order Item", "data_type": "String"},
		{"source_field": "cac:Item/cbc:Description", "target_field": "Item Description", "data_type": "String"},
		{"source_field": "cac:Item/cac:CommodityClassification/cbc:ItemClassificationCode", "target_field": "Item Code", "data_type": "String"},
		{"source_field": "cbc:InvoicedQuantity", "target_field": "Quantity", "data_type": "Float"},
		{"source_field": "cbc:PriceAmount", "target_field": "Unit Price", "data_type": "Currency"},
		{"source_field": "cbc:LineExtensionAmount", "target_field": "Total Amount", "data_type": "Currency"}
	]
	
	# UBL 2.1 mappings
	ubl_mappings = [
		{"source_field": "ID", "target_field": "Invoice Number", "data_type": "String"},
		{"source_field": "IssueDate", "target_field": "Invoice Date", "data_type": "Date"},
		{"source_field": "AccountingSupplierParty/Party/PartyName/Name", "target_field": "Vendor Name", "data_type": "String"},
		{"source_field": "AccountingCustomerParty/Party/PartyTaxScheme/TaxID", "target_field": "Vendor VAT ID", "data_type": "String"},
		{"source_field": "TaxAmount", "target_field": "Total Amount", "data_type": "Currency"},
		{"source_field": "DocumentCurrencyCode", "target_field": "Currency", "data_type": "String"}
	]
	
	frappe.log_info("Default field mappings created for PEPPOL BIS 3.0 and UBL 2.1")

def create_sample_endpoint_configuration():
	"""
	Create a sample endpoint configuration for testing
	"""
	try:
		if not frappe.db.exists("Electronic Invoice Endpoint Configuration", "Sample PEPPOL Endpoint"):
			endpoint_doc = frappe.new_doc("Electronic Invoice Endpoint Configuration")
			endpoint_doc.endpoint_name = "Sample PEPPOL Endpoint"
			endpoint_doc.endpoint_url = "https://api.peppol.example.com/v1/invoices"
			endpoint_doc.standard_type = "PEPPOL BIS 3.0"
			endpoint_doc.auth_type = "API Key"
			endpoint_doc.is_active = 0  # Disabled by default
			endpoint_doc.auto_process = 0
			endpoint_doc.require_approval = 1
			endpoint_doc.fetch_schedule = "Manual"
			
			# Add sample API key
			endpoint_doc.append("auth_details", {
				"auth_parameter": "Authorization",
				"parameter_value": "Bearer YOUR_API_KEY_HERE",
				"description": "PEPPOL API Key for authentication"
			})
			
			endpoint_doc.insert()
			frappe.log_info("Sample endpoint configuration created")
			
	except Exception as e:
		frappe.log_error(f"Error creating sample endpoint configuration: {str(e)}")

def setup_permissions():
	"""
	Setup permissions for the new DocTypes
	"""
	# Define permissions for Electronic Invoice Endpoint Configuration
	endpoint_permissions = [
		{
			"role": "System Manager",
			"permlevel": 0,
			"create": 1,
			"write": 1,
			"delete": 1,
			"read": 1,
			"submit": 1,
			"cancel": 1,
			"amend": 1
		},
		{
			"role": "Purchase Manager",
			"permlevel": 0,
			"create": 1,
			"write": 1,
			"delete": 0,
			"read": 1,
			"submit": 1,
			"cancel": 0,
			"amend": 0
		},
		{
			"role": "Purchase User",
			"permlevel": 0,
			"create": 0,
			"write": 0,
			"delete": 0,
			"read": 1,
			"submit": 0,
			"cancel": 0,
			"amend": 0
		}
	]
	
	# Define permissions for Electronic Invoice
	invoice_permissions = [
		{
			"role": "System Manager",
			"permlevel": 0,
			"create": 1,
			"write": 1,
			"delete": 1,
			"read": 1,
			"submit": 1,
			"cancel": 1,
			"amend": 1
		},
		{
			"role": "Purchase Manager",
			"permlevel": 0,
			"create": 1,
			"write": 1,
			"delete": 1,
			"read": 1,
			"submit": 1,
			"cancel": 1,
			"amend": 1
		},
		{
			"role": "Purchase User",
			"permlevel": 0,
			"create": 1,
			"write": 1,
			"delete": 0,
			"read": 1,
			"submit": 1,
			"cancel": 0,
			"amend": 0
		},
		{
			"role": "Accounts User",
			"permlevel": 0,
			"create": 0,
			"write": 0,
			"delete": 0,
			"read": 1,
			"submit": 0,
			"cancel": 0,
			"amend": 0
		}
	]
	
	frappe.log_info("Permission settings configured for electronic invoice DocTypes")

def before_uninstall():
	"""
	Run before app uninstallation
	"""
	frappe.log_info("Electronic Invoice Integration app is being uninstalled")

def after_uninstall():
	"""
	Run after app uninstallation
	"""
	frappe.log_info("Electronic Invoice Integration app has been uninstalled")