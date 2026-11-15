import frappe

from an_truck_portal.sale_invoice_print import normalize_html


def execute():
	if not frappe.db.exists("Print Format", "sale invoices"):
		return
	doc = frappe.get_doc("Print Format", "sale invoices")
	if doc.doc_type != "Sales Invoice":
		return
	html = normalize_html(doc.html)
	if html != doc.html:
		doc.html = html
		doc.save(ignore_permissions=True)
