# ACL Manufacturing Order Report

Gives A.C.L Polyester its own one-page layout for the existing
**Print → Manufacturing Order Report** (from `arplama_custom_fields`).
Same Print entry for everyone; the layout is chosen per MO by its company:

| MO company | Layout |
|---|---|
| A.C.L Polyester | this module — one compact page (below) |
| everything else (ARPLAMA, BCD) | original `arplama_custom_fields` body, untouched |

Printing a selection mixing companies gives each MO its own layout.

## ACL page

- Same company header (ACL logo) and footer as before.
- Product, quantity, customer, customer ref, source SO, main MO (when printing a
  child), deadline, project; barcode of the MO reference + lot/serial.
- **Production structure**: the printed MO and *every* MO below it, depth-first,
  indented per level. One line per work order (operation, work center,
  expected minutes); MOs without work orders say so.
- The full **MO Description** (`mo_description`) of every MO in the tree,
  line breaks kept, never truncated.

Tree logic (`mrp.production._acl_report_tree`): parent → child links come from
Odoo's production groups (`_get_children()`, same as the "Child MO" button) —
not `origin`, which holds the SO on ACL chains. When printing the main MO, any
chain MO (`arp_main_mo_id`) not reached that way is still listed at level 1.
Cancelled MOs are skipped. Printing a child MO shows that MO as the top level.

## Configuration

System parameter `acl_mo_report.company_ids` — comma-separated `res.company`
ids that get the ACL layout. Not needed in production: defaults to `2`
(A.C.L Polyester).

## Implementation

`report/report_mo_acl.xml` inherits
`arplama_custom_fields.report_manufacturing_order_custom` and only
1. adds `t-if="not o._acl_report_use_layout()"` to the existing per-MO header
   call, and
2. inserts a sibling header call with the ACL page for ACL MOs.

The original body markup is not copied or modified, so changes the partner
makes to the Arplama layout keep working.

## Testing locally

`arplama_custom_fields` isn't in this repo (it lives in the partner's Odoo.sh
git). It was tested on the V19 Docker stack against a throwaway stub of that
module containing prod's header template verbatim, the report's per-MO
structure, and the fields used.

## Deploy

Depends on `arplama_custom_fields`. Hand `acl_mo_report_v19.zip` (or this
folder) to the partner to add to the Odoo.sh repo, then install
*ACL Manufacturing Order Report* from Apps.
