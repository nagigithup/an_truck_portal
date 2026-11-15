"""Targeted compatibility repair for the supplied optional KSA print format."""


def normalize_html(html):
	if "{# An Yuan Motors | ERPNext Sales Invoice | ZATCA Phase 1 #}" not in (html or ""):
		return html
	lines = []
	for line in html.splitlines(keepends=True):
		text = line.strip()
		if text.startswith("{% set settings = frappe.db.get_value('ZATCA Phase 1 Business Settings'"):
			line = "{% set settings = (frappe.db.get_value('ZATCA Phase 1 Business Settings', {'company': doc.company}, ['company', 'vat_registration_number', 'address', 'status', 'type_of_transaction'], as_dict=1) or {}) if frappe.db.exists('DocType', 'ZATCA Phase 1 Business Settings') else {} %}\n"
		elif text.startswith("{% set buyer = frappe.db.get_value('Customer'"):
			line = "{% set buyer = frappe.get_doc('Customer', doc.customer) if doc.customer else {} %}\n"
		elif text.startswith("{% set buyer_cr = frappe.db.get_value('Additional Buyer IDs'"):
			line = "{% set buyer_cr = (frappe.db.get_value('Additional Buyer IDs', {'parent': doc.customer, 'parenttype': 'Customer', 'type_name': 'Commercial Registration Number'}, 'value') or '') if frappe.db.exists('DocType', 'Additional Buyer IDs') else '' %}\n"
		elif text.startswith(
			(
				"{% set ns = namespace(tax_total=0)",
				"{% for tax in doc.taxes %}{% if tax.charge_type == 'On Net Total' and (",
				"{% set tax_amount = ns.tax_total",
				"{% set tax = tax_amount | abs",
				"{% if (tax - (doc.total_taxes_and_charges or 0)",
			)
		):
			continue
		line = line.replace(
			"{% if settings.get('status') == 'Active' and doc.docstatus == 1 %}",
			"{% if settings.get('status') == 'Active' and doc.docstatus == 1 and get_zatca_phase_1_qr_for_invoice is defined %}",
		)
		lines.append(line)
	return "".join(lines)
