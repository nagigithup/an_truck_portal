app_name = "an_truck_portal"
app_title = "AN Truck Portal"
app_publisher = "AN Truck"
app_description = "Modern operational portal for truck import, purchasing, vehicles, inspection and sales"
app_email = "support@anyuanmotors.example"
app_license = "mit"

required_apps = ["erpnext"]
website_route_rules = [
	{"from_route": "/an-truck-portal", "to_route": "an_truck_portal"},
	{"from_route": "/an-truck-portal/<path:app_path>", "to_route": "an_truck_portal"},
]
add_to_apps_screen = [
	{
		"name": "an_truck_portal",
		"logo": "/assets/an_truck_portal/logo.svg",
		"title": "AN Truck Portal",
		"route": "/an-truck-portal/",
		"has_permission": "an_truck_portal.access.can_open",
	}
]
after_install = "an_truck_portal.setup.after_install"
after_migrate = "an_truck_portal.setup.after_migrate"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "an_truck_portal",
# 		"logo": "/assets/an_truck_portal/logo.png",
# 		"title": "AN Truck Portal",
# 		"route": "/an_truck_portal",
# 		"has_permission": "an_truck_portal.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/an_truck_portal/css/an_truck_portal.css"
# app_include_js = "/assets/an_truck_portal/js/an_truck_portal.js"

# include js, css files in header of web template
# web_include_css = "/assets/an_truck_portal/css/an_truck_portal.css"
# web_include_js = "/assets/an_truck_portal/js/an_truck_portal.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "an_truck_portal/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "an_truck_portal/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "an_truck_portal.utils.jinja_methods",
# 	"filters": "an_truck_portal.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "an_truck_portal.install.before_install"
# after_install = "an_truck_portal.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "an_truck_portal.uninstall.before_uninstall"
# after_uninstall = "an_truck_portal.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "an_truck_portal.utils.before_app_install"
# after_app_install = "an_truck_portal.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "an_truck_portal.utils.before_app_uninstall"
# after_app_uninstall = "an_truck_portal.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "an_truck_portal.build.after_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "an_truck_portal.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

doc_events = {
	"Quotation": {
		"validate": "an_truck_portal.consolidation.events.dispatch",
		"before_update_after_submit": "an_truck_portal.consolidation.events.dispatch",
		"before_cancel": "an_truck_portal.consolidation.events.dispatch",
	},
	"Company": {"validate": "an_truck_portal.consolidation.events.dispatch"},
	"Warranty Claim": {
		"before_validate": "an_truck_portal.consolidation.events.dispatch",
		"validate": "an_truck_portal.consolidation.events.dispatch",
		"on_trash": "an_truck_portal.consolidation.events.dispatch",
	},
	"File": {"validate": "an_truck_portal.consolidation.events.dispatch"},
	"Purchase Order": {"validate": "an_truck_portal.consolidation.events.dispatch"},
	"Purchase Receipt": {
		"before_validate": "an_truck_portal.consolidation.events.dispatch",
		"on_submit": "an_truck_portal.consolidation.events.dispatch",
		"on_cancel": "an_truck_portal.consolidation.events.dispatch",
	},
	"Purchase Invoice": {"validate": "an_truck_portal.consolidation.events.dispatch"},
	"Landed Cost Voucher": {
		"validate": [
			"an_truck_portal.consolidation.events.dispatch",
			"an_truck_portal.single_truck_cost.validate_single_truck_cost",
		],
		"on_submit": "an_truck_portal.consolidation.events.dispatch",
		"on_cancel": "an_truck_portal.consolidation.events.dispatch",
	},
	"Payment Entry": {"validate": "an_truck_portal.consolidation.events.dispatch"},
	"Vehicle": {"validate": "an_truck_portal.consolidation.events.dispatch"},
	"Sales Order": {
		"on_submit": "an_truck_portal.consolidation.events.dispatch",
		"on_cancel": "an_truck_portal.consolidation.events.dispatch",
	},
	"Delivery Note": {
		"before_validate": "an_truck_portal.consolidation.events.dispatch",
		"on_submit": "an_truck_portal.consolidation.events.dispatch",
		"on_cancel": "an_truck_portal.consolidation.events.dispatch",
	},
	"Sales Invoice": {
		"before_validate": "an_truck_portal.consolidation.events.dispatch",
		"on_submit": "an_truck_portal.consolidation.events.dispatch",
		"on_cancel": "an_truck_portal.consolidation.events.dispatch",
		"validate": ["an_truck_portal.api.spare_parts_pricing.validate_invoice_rate_overrides"],
		"before_cancel": ["an_truck_portal.api.center_sales.prevent_reported_invoice_cancellation"],
	},
	"Stock Reconciliation": {
		"validate": ["an_truck_portal.single_truck_cost.validate_serial_revaluation"],
		"before_cancel": ["an_truck_portal.single_truck_cost.validate_revaluation_cancel"],
		"on_submit": ["an_truck_portal.serial_vehicle_cost.refresh_vehicle"],
		"on_cancel": ["an_truck_portal.serial_vehicle_cost.refresh_vehicle"],
		"on_change": ["an_truck_portal.serial_vehicle_cost.refresh_vehicle"],
	},
	"Item Price": {"validate": ["an_truck_portal.api.spare_parts_pricing.validate_item_price"]},
}

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"an_truck_portal.tasks.all"
# 	],
# 	"daily": [
# 		"an_truck_portal.tasks.daily"
# 	],
# 	"hourly": [
# 		"an_truck_portal.tasks.hourly"
# 	],
# 	"weekly": [
# 		"an_truck_portal.tasks.weekly"
# 	],
# 	"monthly": [
# 		"an_truck_portal.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "an_truck_portal.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "an_truck_portal.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "an_truck_portal.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "an_truck_portal.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["an_truck_portal.utils.before_request"]
# after_request = ["an_truck_portal.utils.after_request"]

# Job Events
# ----------
# before_job = ["an_truck_portal.utils.before_job"]
# after_job = ["an_truck_portal.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"an_truck_portal.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []

# Consolidated AN Truck business ownership and supported legacy public interfaces.
app_include_css = "/assets/an_truck_portal/css/an_truck.css"
doctype_js = {
	"Quotation": "public/js/vehicle_quotation.js",
	"Vehicle Import File": "public/js/vehicle_import_file.js",
	"Vehicle Master": "public/js/vehicle_master_warranty.js",
	"Warranty Claim": "public/js/warranty_claim.js",
	"Purchase Order": "public/js/purchase_order.js",
	"Purchase Receipt": "public/js/purchase_receipt.js",
	"Purchase Invoice": "public/js/purchase_invoice.js",
	"Landed Cost Voucher": "public/js/landed_cost_voucher.js",
	"Payment Entry": "public/js/payment_entry.js",
	"Sales Invoice": "public/js/sales_invoice_warranty.js",
}
role_home_page = {
	"AN Truck Manager": "/desk/an-truck-portal",
	"AN Truck Import User": "/desk/an-truck-portal",
	"AN Truck Receiving User": "/desk/an-truck-portal",
	"AN Truck Viewer": "/desk/an-truck-portal",
}
jinja = {
	"methods": [
		"an_truck_portal.vehicle_quotation.quotation_print_data",
		"an_truck_portal.financial_vouchers.voucher_print_data",
		"an_truck_portal.api.delivery_notes.delivery_note_print_data",
	]
}
extend_doctype_class = {
	"File": [
		"an_truck_portal.an_truck.doctype.vehicle_specification_template.vehicle_specification_template.PublishedTemplateFileGuard"
	]
}
permission_query_conditions = {
	"Warranty Claim": "an_truck_portal.warranty.access.claim_permission_query",
	"Payment Entry": "an_truck_portal.voucher_permissions.payment_query",
	"Company": "an_truck_portal.voucher_permissions.company_query",
	"Account": "an_truck_portal.voucher_permissions.account_query",
	"Sales Invoice": "an_truck_portal.voucher_permissions.sales_query",
	"Purchase Invoice": "an_truck_portal.voucher_permissions.purchase_query",
	"Address": "an_truck_portal.voucher_permissions.address_query",
	"Contact": "an_truck_portal.voucher_permissions.contact_query",
}
has_permission = {
	"Warranty Claim": "an_truck_portal.warranty.access.claim_has_permission",
	"Payment Entry": "an_truck_portal.voucher_permissions.has_permission",
	"Company": "an_truck_portal.voucher_permissions.has_permission",
	"Account": "an_truck_portal.voucher_permissions.has_permission",
	"Sales Invoice": "an_truck_portal.voucher_permissions.has_permission",
	"Purchase Invoice": "an_truck_portal.voucher_permissions.has_permission",
	"Address": "an_truck_portal.voucher_permissions.has_permission",
	"Contact": "an_truck_portal.voucher_permissions.has_permission",
}
fixtures = [
	{
		"dt": "Custom Field",
		"filters": [
			[
				"name",
				"in",
				[
					"Purchase Order-custom_vehicle_import_file",
					"Purchase Receipt-custom_vehicle_import_file",
					"Purchase Invoice-custom_vehicle_import_file",
					"Landed Cost Voucher-custom_vehicle_import_file",
					"Payment Entry-custom_vehicle_import_file",
					"Quotation-custom_vehicle_import_file",
					"Sales Order-custom_vehicle_import_file",
					"Delivery Note-custom_vehicle_import_file",
					"Sales Invoice-custom_vehicle_import_file",
					"Quotation Item-custom_vehicle_master",
					"Quotation Item-custom_vin",
					"Quotation Item-custom_vehicle_import_file",
					"Sales Order Item-custom_vehicle_master",
					"Sales Order Item-custom_vin",
					"Sales Order Item-custom_vehicle_import_file",
					"Delivery Note Item-custom_vehicle_master",
					"Delivery Note Item-custom_vin",
					"Delivery Note Item-custom_vehicle_import_file",
					"Sales Invoice Item-custom_vehicle_master",
					"Sales Invoice Item-custom_vin",
					"Sales Invoice Item-custom_vehicle_import_file",
					"Vehicle-custom_vehicle_import_file",
					"Vehicle-custom_vehicle_master",
					"Vehicle-custom_vin",
					"Vehicle-custom_registration_status",
				],
			]
		],
	}
]
before_install = "an_truck_portal.consolidation.migration.prepare"
before_migrate = "an_truck_portal.consolidation.migration.prepare"
before_app_uninstall = "an_truck_portal.consolidation.migration.guard_uninstall"
after_app_uninstall = "an_truck_portal.consolidation.migration.after_uninstall"
after_build = [
	"an_truck_portal.www.an_truck_portal._asset_manifest",
	"an_truck_portal.consolidation.migration.ensure_legacy_assets",
]
override_whitelisted_methods = {
	"an_truck.an_truck.doctype.vehicle_import_file.vehicle_import_file.refresh_import_file_totals": "an_truck_portal.an_truck.doctype.vehicle_import_file.vehicle_import_file.refresh_import_file_totals",
	"an_truck.an_truck.doctype.vehicle_master.vehicle_master.get_vehicle_specifications": "an_truck_portal.an_truck.doctype.vehicle_master.vehicle_master.get_vehicle_specifications",
	"an_truck.an_truck.doctype.vehicle_master.vehicle_master.get_template_specifications": "an_truck_portal.an_truck.doctype.vehicle_master.vehicle_master.get_template_specifications",
	"an_truck.an_truck.doctype.vehicle_specification_template.vehicle_specification_template.publish_template": "an_truck_portal.an_truck.doctype.vehicle_specification_template.vehicle_specification_template.publish_template",
	"an_truck.an_truck.doctype.vehicle_specification_template.vehicle_specification_template.create_revision": "an_truck_portal.an_truck.doctype.vehicle_specification_template.vehicle_specification_template.create_revision",
	"an_truck.an_truck.doctype.vehicle_specification_template.vehicle_specification_template.get_linked_vehicles": "an_truck_portal.an_truck.doctype.vehicle_specification_template.vehicle_specification_template.get_linked_vehicles",
	"an_truck.an_truck.doctype.vehicle_specification_template.vehicle_specification_template.get_linked_vehicle_count": "an_truck_portal.an_truck.doctype.vehicle_specification_template.vehicle_specification_template.get_linked_vehicle_count",
	"an_truck.an_truck.doctype.vehicle_specification_template.vehicle_specification_template.template_query": "an_truck_portal.an_truck.doctype.vehicle_specification_template.vehicle_specification_template.template_query",
	"an_truck.an_truck.report.vehicle_profit_and_partner_share.vehicle_profit_and_partner_share.mark_profit_distributed": "an_truck_portal.an_truck.report.vehicle_profit_and_partner_share.vehicle_profit_and_partner_share.mark_profit_distributed",
	"an_truck.api.get_vehicle_import_summary": "an_truck_portal.api.get_vehicle_import_summary",
	"an_truck.portal.get_portal_data": "an_truck_portal.portal.get_portal_data",
	"an_truck.portal_lookups.get_supplier_form_options": "an_truck_portal.portal_lookups.get_supplier_form_options",
	"an_truck.portal_parties.get_options": "an_truck_portal.portal_parties.get_options",
	"an_truck.portal_parties.link_options": "an_truck_portal.portal_parties.link_options",
	"an_truck.portal_parties.list_parties": "an_truck_portal.portal_parties.list_parties",
	"an_truck.portal_parties.get_party": "an_truck_portal.portal_parties.get_party",
	"an_truck.portal_parties.save_party": "an_truck_portal.portal_parties.save_party",
	"an_truck.portal_search.search": "an_truck_portal.portal_search.search",
	"an_truck.portal_search.get_vin_summary": "an_truck_portal.portal_search.get_vin_summary",
	"an_truck.transactions.get_unified_screen_data": "an_truck_portal.transactions.get_unified_screen_data",
	"an_truck.transactions.get_import_workspace": "an_truck_portal.transactions.get_import_workspace",
	"an_truck.transactions.get_import_form_options": "an_truck_portal.transactions.get_import_form_options",
	"an_truck.transactions.get_purchase_order_items": "an_truck_portal.transactions.get_purchase_order_items",
	"an_truck.transactions.create_purchase_order": "an_truck_portal.transactions.create_purchase_order",
	"an_truck.transactions.create_purchase_receipt": "an_truck_portal.transactions.create_purchase_receipt",
	"an_truck.transactions.create_purchase_invoice": "an_truck_portal.transactions.create_purchase_invoice",
	"an_truck.transactions.create_payment_entry": "an_truck_portal.transactions.create_payment_entry",
	"an_truck.transactions.create_landed_cost_voucher": "an_truck_portal.transactions.create_landed_cost_voucher",
	"an_truck.transactions.create_customer_quotation": "an_truck_portal.transactions.create_customer_quotation",
	"an_truck.transactions.create_sales_order": "an_truck_portal.transactions.create_sales_order",
	"an_truck.transactions.create_delivery_note": "an_truck_portal.transactions.create_delivery_note",
	"an_truck.transactions.create_sales_invoice": "an_truck_portal.transactions.create_sales_invoice",
	"an_truck.transactions.complete_vehicle_information": "an_truck_portal.transactions.complete_vehicle_information",
	"an_truck.transactions.start_vehicle_inspection": "an_truck_portal.transactions.start_vehicle_inspection",
	"an_truck.vehicle_quotation.template_options": "an_truck_portal.vehicle_quotation.template_options",
	"an_truck.vehicle_quotation.template_query": "an_truck_portal.vehicle_quotation.template_query",
	"an_truck.vehicle_quotation.refresh_specifications": "an_truck_portal.vehicle_quotation.refresh_specifications",
	"an_truck.warranty.backfill.execute_historical_backfill": "an_truck_portal.warranty.backfill.execute_historical_backfill",
	"an_truck.warranty.portal_api.get_portal_context": "an_truck_portal.warranty.portal_api.get_portal_context",
	"an_truck.warranty.portal_api.get_dashboard": "an_truck_portal.warranty.portal_api.get_dashboard",
	"an_truck.warranty.portal_api.search_vin": "an_truck_portal.warranty.portal_api.search_vin",
	"an_truck.warranty.portal_api.get_warranty": "an_truck_portal.warranty.portal_api.get_warranty",
	"an_truck.warranty.portal_api.list_claims": "an_truck_portal.warranty.portal_api.list_claims",
	"an_truck.warranty.portal_api.get_claim": "an_truck_portal.warranty.portal_api.get_claim",
	"an_truck.warranty.portal_api.create_claim": "an_truck_portal.warranty.portal_api.create_claim",
	"an_truck.warranty.portal_api.update_claim": "an_truck_portal.warranty.portal_api.update_claim",
	"an_truck.warranty.portal_api.apply_claim_action": "an_truck_portal.warranty.portal_api.apply_claim_action",
	"an_truck.warranty.portal_api.upload_claim_file": "an_truck_portal.warranty.portal_api.upload_claim_file",
	"an_truck.warranty.portal_api.download_claim_file": "an_truck_portal.warranty.portal_api.download_claim_file",
	"an_truck.warranty.reporting.get_warranty_dashboard": "an_truck_portal.warranty.reporting.get_warranty_dashboard",
	"an_truck.warranty.reporting.get_vehicle_warranty_summary": "an_truck_portal.warranty.reporting.get_vehicle_warranty_summary",
	"an_truck.warranty.workflow.get_vehicle_warranty_context": "an_truck_portal.warranty.workflow.get_vehicle_warranty_context",
	"an_truck.warranty.workflow.get_invoice_warranty_context": "an_truck_portal.warranty.workflow.get_invoice_warranty_context",
	"an_truck.warranty.workflow.get_warranty_configuration": "an_truck_portal.warranty.workflow.get_warranty_configuration",
	"an_truck.warranty.workflow.create_warranty_from_invoice": "an_truck_portal.warranty.workflow.create_warranty_from_invoice",
}
scheduler_events = {
	"hourly": [
		"an_truck_portal.consolidation.events.expire_vehicle_warranties",
		"an_truck_portal.consolidation.events.send_warranty_expiry_reminders",
	]
}
