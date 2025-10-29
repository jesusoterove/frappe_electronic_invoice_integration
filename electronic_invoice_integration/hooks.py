from . import __version__ as version

app_name = "electronic_invoice_integration"
app_title = "Electronic Invoice Integration"
app_publisher = "MiniMax Agent"
app_description = "Comprehensive electronic invoice integration for ERPNext with AI-powered matching and processing"
app_icon = "octicon octicon-file-directory"
app_color = "blue"
app_email = "support@minimax.com"
app_license = "MIT"

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
app_include_css = "/assets/electronic_invoice_integration/css/electronic_invoice_integration.css"
app_include_js = "/assets/electronic_invoice_integration/js/electronic_invoice_integration.js"

# include js, css files in header of web template.html
# web_include_css = "/assets/electronic_invoice_integration/css/electronic_invoice_integration.css"
# web_include_js = "/assets/electronic_invoice_integration/js/electronic_invoice_integration.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "electronic_invoice_integration/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/page.js"}

# include js in doctype views
# doctype_js = {
#     "Electronic Invoice Endpoint Configuration": "electronic_invoice_integration/doctype/electronic_invoice_endpoint_configuration/electronic_invoice_endpoint_configuration.js"
# }
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Standard DocTypes
# ------------------

# bulk actions
doc_events = {
    "Electronic Invoice": {
        "validate": "electronic_invoice_integration.docutils.validate_electronic_invoice",
        "on_submit": "electronic_invoice_integration.docutils.process_electronic_invoice"
    },
    "Purchase Invoice": {
        "validate": "electronic_invoice_integration.docutils.validate_purchase_invoice"
    }
}

# Scheduled Tasks
# ---------------

scheduler_events = {
    "every_15_minutes": [
        "electronic_invoice_integration.tasks.fetch_electronic_invoices"
    ],
    "daily": [
        "electronic_invoice_integration.tasks.daily_invoice_cleanup"
    ]
}

# Testing
# -------

# before_tests = "electronic_invoice_integration.install.before_tests"

# Overriding DocTypes
# ------------------
# Override doctype-class-method
# document_class = "electronic_invoice_integration.overrides.PurchaseInvoice"
# override_doctype_class = {
#     "Purchase Invoice": "electronic_invoice_integration.overrides.PurchaseInvoice"
# }

# auto_repeat = {
#     "DocType Name": {
#         #attribute should be a valid DocType field name
#         "reference_field": "template",
#         "next_by_field": "next_date",
#     }
# }

# Jinja
# ----------

# make jinja available everywhere
jinja = {
    "methods": "electronic_invoice_integration.jinja_methods"
}

# Installation
# ------------

# before_install = "electronic_invoice_integration.install.before_install"
after_install = "electronic_invoice_integration.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "electronic_invoice_integration.uninstall.before_uninstall"
# after_uninstall = "electronic_invoice_integration.uninstall.after_uninstall"

# Integration Setup
# ----------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "electronic_invoice_integration.utils.before_app_install"
# after_app_install = "electronic_invoice_integration.utils.after_app_install"

# Integration Cleanup
# ------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "electronic_invoice_integration.utils.before_app_uninstall"
# after_app_uninstall = "electronic_invoice_integration.utils.after_app_uninstall"

# Migration
# --------

# before_migrate = "electronic_invoice_integration.migrations.before_migrate"
# after_migrate = "electronic_invoice_integration.migrations.after_migrate"

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_dash_page = {
#     "Purchase Invoice": "electronic_invoice_integration.overrides.PurchaseInvoiceDashboard"
# }

# Website user generator
# -----------------------

# after_website_login = "electronic_invoice_integration.applications.after_website_login"

# DocType: electronic_invoice_integration
# -----------------------------------

# document_events = {
#     "electronic_invoice_integration": {
#         "validate": "electronic_invoice_integration.overrides.electronic_invoice_integration.validate",
#         "before_save": "electronic_invoice_integration.overrides.electronic_invoice_integration.before_save",
#         "after_save": "electronic_invoice_integration.overrides.electronic_invoice_integration.after_save",
#     }
# }

# Scheduled Tasks
# --------------

# scheduler_events = {
#     "electronic_invoice_integration": {
#         "daily": "electronic_invoice_integration.tasks.daily",
#         "hourly": "electronic_invoice_integration.tasks.hourly",
#         "weekly": "electronic_invoice_integration.tasks.weekly",
#         "monthly": "electronic_invoice_integration.tasks.monthly",
#     }
# }

# Testing
# -------

# before_tests = "electronic_invoice_integration.install.before_tests"

# Overriding Methods
# --------------------
# override_whitelisted_methods = {
#     "frappe.desk.doctype.event.event.get_events": "electronic_invoice_integration.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
#     "Purchase Invoice": "electronic_invoice_integration.dashboard_overrides.get_dashboard_data"
# }