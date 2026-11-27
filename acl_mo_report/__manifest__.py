{
    "name": "ACL Manufacturing Order Report",
    "summary": "ACL-specific one-page layout for the 'Manufacturing Order Report' print: "
               "full MO tree (main + all lower-level MOs) with work centers and MO descriptions",
    "version": "19.0.1.1.1",
    "category": "Manufacturing/Manufacturing",
    "author": "Miguel Vanduffel",
    "maintainer": "Miguel Vanduffel",
    "company": "Arplama",
    "license": "LGPL-3",
    # arplama_custom_fields provides the report being extended
    # (report_manufacturing_order_custom + its company-aware header) and the
    # arp_main_mo_id / mo_description fields used to build the tree.
    "depends": ["mrp", "arplama_custom_fields"],
    "data": [
        "report/report_mo_acl.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
}
