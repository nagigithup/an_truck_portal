"""Transactional request identities on standard ERPNext documents, never a ledger."""

import hashlib
import json

import frappe
from frappe import _
from frappe.utils import cstr

TOKEN = "custom_portal_sales_request"
PAYLOAD = "custom_portal_sales_payload"


def fingerprint(data):
	return hashlib.sha256(
		json.dumps(data, sort_keys=True, ensure_ascii=False, default=str).encode()
	).hexdigest()


def document_result(doc):
	return {"doctype": doc.doctype, "name": doc.name, "docstatus": doc.docstatus, "status": doc.status}


class CreationRequest:
	def __init__(self, doctype, operation, key, data):
		if doctype not in {"Quotation", "Sales Order", "Sales Invoice", "Payment Entry"}:
			raise ValueError("Unsupported request document")
		if not isinstance(key, str) or not key.strip() or len(key) > 100:
			frappe.throw(_("Unable to safely process this document. Please reopen the form and try again."))
		self.doctype = doctype
		self.token = fingerprint([doctype, operation, frappe.session.user, key])
		self.payload = fingerprint(data)
		# Payment Entry already has this unique, version-controlled audit mechanism.
		self.token_field = "custom_portal_voucher_request" if doctype == "Payment Entry" else TOKEN
		self.payload_field = "custom_portal_voucher_payload" if doctype == "Payment Entry" else PAYLOAD

	def existing(self, *, current_read=False):
		# Never gap-lock an absent token before building a document: concurrent
		# requests can otherwise deadlock against the native naming-series lock.
		# After a unique conflict/source lock, use a current read rather than the
		# transaction's earlier repeatable-read snapshot.
		name = frappe.db.get_value(
			self.doctype, {self.token_field: self.token}, "name", for_update=current_read
		)
		if not name:
			return None
		doc = frappe.get_doc(self.doctype, name, for_update=True)
		doc.check_permission("read")
		if cstr(doc.get(self.payload_field)) != self.payload:
			frappe.throw(_("This request was already used with different data."))
		return doc

	def insert(self, doc):
		if doc.doctype != self.doctype:
			raise ValueError("Request document mismatch")
		doc.set(self.token_field, self.token)
		doc.set(self.payload_field, self.payload)
		# The unique database key arbitrates concurrent requests until native request
		# commit. Redis locks/cache entries released before that commit are insufficient.
		frappe.db.savepoint("portal_creation_request")
		messages_before_insert = list(frappe.local.message_log)
		try:
			doc.insert()
		except (frappe.UniqueValidationError, frappe.DuplicateEntryError):
			frappe.db.rollback(save_point="portal_creation_request")
			if existing := self.existing(current_read=True):
				# Native unique validation emits a popup before raising. The competing
				# request succeeded; retain earlier messages, not this failed insert's alert.
				frappe.local.message_log = messages_before_insert
				return existing, False
			raise
		return doc, True
