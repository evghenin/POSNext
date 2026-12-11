# Copyright (c) 2026, BrainWise and contributors
# For license information, please see license.txt

"""Tests for pos_next.permissions.

Run via ``bench --site <site> run-tests --module pos_next.test_permissions``.
"""

import os

import frappe
from frappe.tests.utils import FrappeTestCase

from pos_next import hooks
from pos_next.permissions import ensure_pos_next_permissions


class TestPOSNextPermissions(FrappeTestCase):
	def setUp(self):
		super().setUp()
		if not frappe.db.exists("Role", "POSNext Cashier"):
			frappe.get_doc({"doctype": "Role", "role_name": "POSNext Cashier"}).insert(
				ignore_permissions=True
			)

	def test_no_custom_docperm_fixture(self):
		fixture_doctypes = [
			(f.get("dt") or f.get("doctype")) if isinstance(f, dict) else f for f in hooks.fixtures
		]
		self.assertNotIn("Custom DocPerm", fixture_doctypes)

		fixture_path = frappe.get_app_path("pos_next", "fixtures", "custom_docperm.json")
		self.assertFalse(os.path.exists(fixture_path))

	def test_seeds_missing_role_while_preserving_standard_docperms(self):
		doctype = "Territory"
		role = "POSNext Cashier"
		self.assertTrue(frappe.db.exists("Role", role))

		frappe.db.delete("Custom DocPerm", {"parent": doctype})

		standard_roles = {
			r.role
			for r in frappe.get_all("DocPerm", filters={"parent": doctype}, fields=["role"])
		}
		self.assertTrue(standard_roles)

		created = ensure_pos_next_permissions([(doctype, role, 0, {"read": 1, "export": 1})])
		self.assertEqual(created, 1)

		custom_rows = frappe.get_all(
			"Custom DocPerm",
			filters={"parent": doctype},
			fields=["role", "read", "write", "export"],
		)
		custom_roles = {r.role for r in custom_rows}

		self.assertTrue(standard_roles.issubset(custom_roles))
		self.assertIn(role, custom_roles)

		cashier_row = next(r for r in custom_rows if r.role == role)
		self.assertEqual(cashier_row.read, 1)
		self.assertEqual(cashier_row.export, 1)
		self.assertEqual(cashier_row.write, 0)

	def test_does_not_overwrite_user_customized_permissions(self):
		doctype = "Territory"
		role = "POSNext Cashier"

		frappe.db.delete("Custom DocPerm", {"parent": doctype})
		ensure_pos_next_permissions([(doctype, role, 0, {"read": 1, "export": 1})])

		perm_name = frappe.db.get_value(
			"Custom DocPerm",
			{"parent": doctype, "role": role, "permlevel": 0, "if_owner": 0},
			"name",
		)
		self.assertTrue(perm_name)
		frappe.db.set_value("Custom DocPerm", perm_name, {"write": 1, "export": 0})

		created = ensure_pos_next_permissions([(doctype, role, 0, {"read": 1, "export": 1})])
		self.assertEqual(created, 0)

		updated = frappe.db.get_value(
			"Custom DocPerm", perm_name, ["read", "write", "export"], as_dict=True
		)
		self.assertEqual(updated.read, 1)
		self.assertEqual(updated.write, 1)
		self.assertEqual(updated.export, 0)
