{
    "name": "Arplama Shop Floor Merge",
    "summary": "Select cards on the Shop Floor with a tick box and merge the selected manufacturing orders into one",
    "version": "19.0.1.0.0",
    "category": "Manufacturing/Manufacturing",
    "author": "Miguel Vanduffel",
    "maintainer": "Miguel Vanduffel",
    "company": "Arplama",
    "license": "LGPL-3",
    "depends": ["mrp_workorder"],
    "data": [],
    "assets": {
        "web.assets_backend": [
            "arplama_shop_floor_merge/static/src/selection.js",
            "arplama_shop_floor_merge/static/src/mrp_display_record_patch.js",
            "arplama_shop_floor_merge/static/src/mrp_display_patch.js",
            "arplama_shop_floor_merge/static/src/shop_floor_merge.xml",
            "arplama_shop_floor_merge/static/src/shop_floor_merge.scss",
        ],
    },
    "installable": True,
    "application": False,
    "auto_install": False,
}
