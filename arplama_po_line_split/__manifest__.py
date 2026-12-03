{
    "name": "Arplama - Split PO lines",
    "summary": "Split button on RFQs: split line quantities into separate lines in the same PO",
    "version": "19.0.1.0.0",
    "category": "Inventory/Purchase",
    "author": "Arplama Group",
    "license": "LGPL-3",
    "depends": [
        "purchase",
        # Provides the 'Create Advance Bill' button we position next to
        "sm_purchase_order_invoicing_currency",
    ],
    "data": [
        "security/ir.model.access.csv",
        "wizard/purchase_order_split_views.xml",
        "views/purchase_order_views.xml",
    ],
    "installable": True,
    "application": False,
}
