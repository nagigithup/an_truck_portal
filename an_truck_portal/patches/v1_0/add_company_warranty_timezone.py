import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields


def execute():
	create_custom_fields(
		{
			"Company": [
				{
					"fieldname": "custom_warranty_timezone",
					"label": "Warranty Processing Time Zone",
					"fieldtype": "Data",
					"description": "IANA time zone used for date-based vehicle warranty processing, for example Asia/Riyadh.",
					"insert_after": "country",
				},
			]
		},
		update=True,
	)

	# Metadata only. A site administrator chooses the company's warranty time
	# zone; installation must not infer or write existing company configuration.
