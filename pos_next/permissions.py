"""Programmatic permission seeding for POS Next.

Instead of shipping Custom DocPerm records as fixtures (which bypass
``setup_custom_perms`` and wipe out standard ERPNext DocPerm rules, and
overwrite administrator customizations on every ``bench migrate``), POS Next
seeds its initial role permissions once during ``after_install``.

Rules are strictly create-if-missing: if a Custom DocPerm row already exists
for ``(doctype, role, permlevel, if_owner=0)``, it is left untouched.
"""

import frappe
from frappe.core.doctype.doctype.doctype import validate_permissions_for_doctype
from frappe.permissions import setup_custom_perms

_PERM_FLAGS = (
	"read",
	"write",
	"create",
	"delete",
	"submit",
	"cancel",
	"amend",
	"select",
	"report",
	"export",
	"import",
	"print",
	"email",
	"share",
)

# Initial permissions for POS Next roles on standard ERPNext DocTypes.
# Each tuple is (doctype, role, permlevel, {perm_flag: 1, ...}).
DEFAULT_POS_NEXT_PERMISSIONS: tuple[tuple[str, str, int, dict[str, int]], ...] = (
	(
		"Account",
		"POSNext Cashier",
		0,
		{"read": 1, "select": 1, "export": 1},
	),
	(
		"Promotional Scheme",
		"POSNext Cashier",
		0,
		{"read": 1, "export": 1},
	),
	(
		"POS Closing Entry",
		"POSNext Cashier",
		0,
		{
			"read": 1,
			"write": 1,
			"create": 1,
			"submit": 1,
			"cancel": 1,
			"amend": 1,
			"report": 1,
			"export": 1,
			"print": 1,
		},
	),
	(
		"Sales Invoice",
		"POSNext Cashier",
		0,
		{
			"read": 1,
			"write": 1,
			"create": 1,
			"submit": 1,
			"cancel": 1,
			"amend": 1,
			"report": 1,
			"export": 1,
			"print": 1,
		},
	),
	(
		"Territory",
		"POSNext Cashier",
		0,
		{"read": 1, "export": 1},
	),
	(
		"POS Opening Entry",
		"POSNext Cashier",
		0,
		{"read": 1, "write": 1, "create": 1, "amend": 1, "export": 1},
	),
	(
		"POS Profile",
		"POSNext Cashier",
		0,
		{"read": 1, "export": 1},
	),
	(
		"Payment Entry",
		"POSNext Cashier",
		0,
		{"read": 1, "write": 1, "create": 1, "submit": 1, "export": 1},
	),
	(
		"Customer",
		"POSNext Cashier",
		0,
		{
			"read": 1,
			"write": 1,
			"create": 1,
			"select": 1,
			"report": 1,
			"export": 1,
			"print": 1,
		},
	),
	(
		"Bin",
		"POSNext Cashier",
		0,
		{"read": 1, "select": 1, "report": 1},
	),
	(
		"Item",
		"POSNext Cashier",
		0,
		{"read": 1, "select": 1, "report": 1},
	),
	(
		"Warehouse",
		"POSNext Cashier",
		0,
		{"read": 1, "select": 1, "report": 1},
	),
	(
		"Serial and Batch Bundle",
		"POSNext Cashier",
		0,
		{
			"read": 1,
			"write": 1,
			"create": 1,
			"delete": 1,
			"submit": 1,
			"cancel": 1,
			"export": 1,
		},
	),
	(
		"Journal Entry",
		"Nexus POS Manager",
		0,
		{"read": 1, "select": 1, "report": 1, "export": 1, "print": 1},
	),
)


def ensure_pos_next_permissions(rules=None) -> int:
	"""Seed missing Custom DocPerm rules for POS Next roles without overwriting existing ones.

	Before inserting a new Custom DocPerm row for a DocType, ``setup_custom_perms``
	is called so that all standard ``DocPerm`` rows are copied into ``Custom DocPerm``
	first (preserving ERPNext defaults). If a Custom DocPerm row already exists for
	the given ``(doctype, role, permlevel, if_owner=0)``, it is skipped untouched.

	Returns:
		Number of newly created Custom DocPerm rows.
	"""
	created = 0
	touched_doctypes: set[str] = set()

	for doctype, role, permlevel, perms in rules or DEFAULT_POS_NEXT_PERMISSIONS:
		if not frappe.db.exists("DocType", doctype) or not frappe.db.exists("Role", role):
			continue

		if frappe.db.exists(
			"Custom DocPerm",
			{"parent": doctype, "role": role, "permlevel": permlevel, "if_owner": 0},
		):
			continue

		setup_custom_perms(doctype)

		doc = frappe.get_doc(
			{
				"doctype": "Custom DocPerm",
				"parent": doctype,
				"parenttype": "DocType",
				"parentfield": "permissions",
				"role": role,
				"permlevel": permlevel,
				"if_owner": 0,
				**{flag: 0 for flag in _PERM_FLAGS},
				**perms,
			}
		)
		doc.insert(ignore_permissions=True)
		touched_doctypes.add(doctype)
		created += 1

	for doctype in touched_doctypes:
		validate_permissions_for_doctype(doctype)

	return created
