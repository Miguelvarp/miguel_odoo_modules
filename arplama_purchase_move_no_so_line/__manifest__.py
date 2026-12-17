{
    "name": "Arplama - No extra SO lines from purchase moves",
    "version": "19.0.1.0.0",
    "summary": "Stop Odoo from adding 0-qty sale order lines when a "
               "purchase receipt is returned (e.g. to Inter Company Transit)",
    "description": """
When a purchase order is part of a sale order's supply chain
(SO -> MO -> component PO), all its transfers share the SO's stock
reference. If such a transfer is returned and sent out to a customer or
transit location (e.g. returning an intercompany receipt from BCD to
Inter Company Transit), standard Odoo (sale_stock) adds an extra sale
order line with 0 ordered / X delivered for the product.

This module removes those extra lines again right after validation,
but only when:
  * the stock move is linked to a purchase order line, and
  * the move had no sale order line before validation, and
  * the line Odoo created has 0 ordered quantity and is not invoiced.

Dropship moves (which already carry a sale order line) and normal
customer deliveries are not affected.
""",
    "author": "Arplama Group",
    "category": "Inventory/Inventory",
    "license": "LGPL-3",
    "depends": ["sale_stock", "purchase_stock"],
    "data": [],
    "installable": True,
    "application": False,
}
