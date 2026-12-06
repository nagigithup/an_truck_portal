from collections import defaultdict

import frappe
from frappe import _
from frappe.printing.doctype.print_format.print_format import check_print_format_roles
from frappe.utils import cint, cstr, flt, strip_html

from an_truck_portal.access import require_read

PRINT_FORMAT = "AN Truck Delivery Note"
DOCTYPE = "Delivery Note"
NOTE_FIELDS = ["name", "posting_date", "customer", "customer_name", "status", "docstatus"]


def _invoice_query(filters=None):
	return frappe.qb.get_query(
		"Sales Invoice", fields=["name"], filters=filters, ignore_permissions=False, order_by=""
	)


def _note_items(notes):
	return frappe.get_all(
		"Delivery Note Item",
		filters={"parenttype": DOCTYPE, "parent": ["in", notes]},
		fields=["parent", "custom_vin", "serial_no", "serial_and_batch_bundle", "against_sales_invoice"],
		order_by="idx asc",
	)


def _serials_by_bundle(bundles):
	serials = defaultdict(list)
	if bundles:
		for row in frappe.get_all(
			"Serial and Batch Entry",
			filters={"parenttype": "Serial and Batch Bundle", "parent": ["in", list(bundles)]},
			fields=["parent", "serial_no"],
			order_by="idx asc",
		):
			if row.serial_no:
				serials[row.parent].append(row.serial_no)
	return serials


def _add_note_links(rows):
	if not rows:
		return
	notes = [row.name for row in rows]
	items = _note_items(notes)
	serials = _serials_by_bundle(
		{row.serial_and_batch_bundle for row in items if row.serial_and_batch_bundle}
	)
	vins, invoices = defaultdict(list), defaultdict(set)
	for item in items:
		vins[item.parent].extend(
			[item.custom_vin]
			if item.custom_vin
			else serials[item.serial_and_batch_bundle] or cstr(item.serial_no).splitlines()
		)
		if item.against_sales_invoice:
			invoices[item.parent].add(item.against_sales_invoice)
	if frappe.has_permission("Sales Invoice", "read"):
		for item in frappe.get_all(
			"Sales Invoice Item",
			filters={"parenttype": "Sales Invoice", "delivery_note": ["in", notes]},
			fields=["parent", "delivery_note"],
		):
			invoices[item.delivery_note].add(item.parent)
		candidates = set().union(*invoices.values())
		visible = (
			set(_invoice_query({"name": ["in", list(candidates)]}).run(pluck=True)) if candidates else set()
		)
	else:
		visible = set()
	for row in rows:
		row.vins = list(dict.fromkeys(vin.strip() for vin in vins[row.name] if vin.strip()))
		row.sales_invoices = sorted(invoices[row.name] & visible)


def list_delivery_notes(company=None, search=None, page=1, page_length=20):
	page, page_length = max(cint(page), 1), min(max(cint(page_length), 1), 100)
	filters = {"company": company} if company else {}
	notes = frappe.qb.DocType(DOCTYPE)
	items = frappe.qb.DocType("Delivery Note Item")
	invoice_items = frappe.qb.DocType("Sales Invoice Item")
	serials = frappe.qb.DocType("Serial and Batch Entry")
	criteria = None
	if search := cstr(search).strip()[:100]:
		pattern = f"%{search}%"
		matching_serials = (
			frappe.qb.from_(serials).select(serials.parent).where(serials.serial_no.like(pattern))
		)
		item_match = items.custom_vin.like(pattern) | items.serial_no.like(pattern)
		item_match |= items.serial_and_batch_bundle.isin(matching_serials)
		criteria = notes.name.like(pattern) | notes.customer.like(pattern) | notes.customer_name.like(pattern)
		if frappe.has_permission("Sales Invoice", "read"):
			matching_invoices = _invoice_query({"name": ["like", pattern]})
			item_match |= items.against_sales_invoice.isin(matching_invoices)
			criteria |= notes.name.isin(
				frappe.qb.from_(invoice_items)
				.select(invoice_items.delivery_note)
				.where(invoice_items.parent.isin(matching_invoices))
			)
		criteria |= notes.name.isin(frappe.qb.from_(items).select(items.parent).where(item_match))

	def query(fields, order_by=""):
		result = frappe.qb.get_query(
			DOCTYPE, fields=fields, filters=filters, ignore_permissions=False, order_by=order_by
		)
		return result.where(criteria) if criteria is not None else result

	rows = (
		query(NOTE_FIELDS, "posting_date desc, name desc")
		.limit(page_length)
		.offset((page - 1) * page_length)
		.run(as_dict=True)
	)
	_add_note_links(rows)
	total = query([{"COUNT": "name", "as": "count"}]).run(pluck=True)[0]
	return {"rows": rows, "page": page, "page_length": page_length, "total": total}


def linked_delivery_note_names(invoice):
	"""Resolve the native links in both sales flows before applying Delivery Note permissions."""
	if not frappe.has_permission(DOCTYPE, "read"):
		return []
	names = {row.delivery_note for row in invoice.items if row.delivery_note}
	names.update(
		frappe.get_all(
			"Delivery Note Item",
			filters={"parenttype": DOCTYPE, "against_sales_invoice": invoice.name},
			pluck="parent",
		)
	)
	return (
		frappe.get_list(DOCTYPE, filters={"name": ["in", list(names)]}, pluck="name", limit=0)
		if names
		else []
	)


@frappe.whitelist(methods=["GET"])
def get_delivery_note(name, include_print=False):
	require_read(DOCTYPE)
	doc = frappe.get_doc(DOCTYPE, name)
	doc.check_permission("read")
	row = frappe._dict({field: doc.get(field) for field in NOTE_FIELDS})
	_add_note_links([row])
	row.letterhead = doc.letter_head or frappe.get_cached_value("Company", doc.company, "default_letter_head")
	settings = frappe.get_cached_doc("Print Settings")
	row.can_print = (
		doc.docstatus == 1
		or (doc.docstatus == 0 and settings.allow_print_for_draft)
		or (doc.docstatus == 2 and settings.allow_print_for_cancelled)
	)
	if not row.can_print:
		row.items = [{"name": item.name, "item": item.item_name, "quantity": item.qty} for item in doc.items]
	elif cint(include_print):
		from frappe.core.doctype.access_log.access_log import make_access_log
		from frappe.www.printview import get_rendered_template

		print_format = get_delivery_note_print_format()
		row.print_html = get_rendered_template(
			doc, print_format=print_format, no_letterhead=False, letterhead=row.letterhead
		)
		make_access_log(
			doctype=DOCTYPE,
			document=doc.name,
			file_type="PDF",
			method="Print",
			page=f"Print Format: {print_format.name}",
		)
	return row


def get_delivery_note_print_format():
	if frappe.db.exists(
		"Print Format",
		{
			"name": PRINT_FORMAT,
			"doc_type": DOCTYPE,
			"print_format_type": "Jinja",
			"custom_format": 1,
			"raw_printing": 0,
			"disabled": 0,
		},
	):
		print_format = frappe.get_cached_doc("Print Format", PRINT_FORMAT)
		check_print_format_roles(print_format)
		return print_format
	frappe.throw(_("Delivery Note print format is unavailable."), frappe.DoesNotExistError)


@frappe.whitelist(methods=["GET"])
def download_delivery_note(name):
	from frappe.utils.print_format import download_pdf

	require_read(DOCTYPE)
	doc = frappe.get_doc(DOCTYPE, name)
	doc.check_permission("read")
	print_format = get_delivery_note_print_format()
	download_pdf(
		doctype=DOCTYPE,
		name=doc.name,
		format=print_format.name,
		doc=doc,
		letterhead=doc.letter_head or frappe.get_cached_value("Company", doc.company, "default_letter_head"),
		settings=frappe.as_json({"pdf_page_size": "A4", "page_orientation": "Portrait"}),
	)


def _legacy_vehicle_print_fields(doc):
	"""Use the saved delivery's vehicle references to prepare an unsigned form."""
	from an_truck_portal.an_truck.doctype.vehicle_master.vehicle_master import (
		resolve_vehicle_rows,
		stored_vehicle_fields,
	)
	from an_truck_portal.services import get_serials_for_row

	items = doc.get("items") or []
	if cint(doc.get("is_return")) or len(items) != 1 or flt(items[0].qty) != 1:
		return {}

	item = items[0]
	vehicle_name = item.get("custom_vehicle_master")
	saved_vin = item.get("custom_vin")
	serials = get_serials_for_row(item) if not saved_vin else []
	vin = saved_vin or (serials[0] if len(serials) == 1 else None)
	vehicle = frappe._dict()
	if (vehicle_name or vin) and frappe.has_permission("Vehicle Master", "read"):
		filters = (
			{"name": vehicle_name}
			if vehicle_name
			else {"vin": vin, "item_code": item.item_code, "company": doc.company}
		)
		vehicles = frappe.get_list(
			"Vehicle Master",
			filters=filters,
			fields=stored_vehicle_fields(["name", "vin", "chassis_number", "model", "vehicle_type"]),
			limit=1,
		)
		if vehicles:
			resolve_vehicle_rows(vehicles, extra_fields=("vehicle_type",))
			vehicle = vehicles[0]

	if not (vehicle_name or saved_vin or vehicle):
		return {}

	source_doctype = "Sales Invoice" if item.against_sales_invoice else "Sales Order"
	source_name = item.against_sales_invoice or item.against_sales_order
	visible_source = []
	if source_name and frappe.has_permission(source_doctype, "read"):
		visible_source = frappe.get_list(source_doctype, filters={"name": source_name}, pluck="name", limit=1)

	return {
		"source_doctype": source_doctype,
		"source_name": visible_source[0] if visible_source else None,
		"chassis_number": vin or vehicle.chassis_number or vehicle.vin,
		"vehicle_type": vehicle.vehicle_type,
		"model": vehicle.model,
		"vehicle_description": strip_html(item.description or "").strip() or item.item_name or item.item_code,
		"notes": strip_html(doc.get("instructions") or "").strip(),
	}


def delivery_note_print_data(doc):
	from an_truck_portal.api.sales import DELIVERY_ACCESSORIES, _decode_delivery_acknowledgment

	ack = _decode_delivery_acknowledgment(doc.get("instructions"))
	delivery_fields = ack if isinstance(ack, dict) and ack else _legacy_vehicle_print_fields(doc)
	return {
		"company": frappe.get_cached_value(
			"Company", doc.company, ["company_name", "company_logo", "tax_id"], as_dict=True
		)
		or {},
		"acknowledgment": delivery_fields,
		"accessories": DELIVERY_ACCESSORIES,
		"items": [
			{
				"item_code": item.item_code,
				"item_name": item.item_name,
				"description": strip_html(item.description or ""),
				"quantity": item.get_formatted("qty", doc),
				"uom": item.uom,
				"vin": item.get("custom_vin") or item.serial_no,
			}
			for item in doc.items
		],
	}
