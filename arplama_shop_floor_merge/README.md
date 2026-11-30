# Arplama Shop Floor Merge (Odoo 19)

Adds to the **Shop Floor** screen:

- a **tick box** on every card, left of the MO name. On a work center tab the
  card is a work order; ticking it selects its manufacturing order;
- a floating **Merge** bar (bottom right) as soon as one card is ticked, with
  **Merge** (needs 2+ selected) and **Clear**.

Merge asks for confirmation, then calls Odoo's standard MO merge
(`mrp.production.action_merge`, the same as *Manufacturing → list → Actions →
Merge*). Standard rules apply: same product and BOM, same operation type and
company, no work started, not done/cancelled. If a rule is broken the operator
gets Odoo's error message and nothing changes. The merged MO gets a chatter
note listing the original MOs.

## Install

Depends on `mrp_workorder` (Shop Floor). Add the folder at the top level of the
Odoo.sh repo, push to a **staging** branch, install *Arplama Shop Floor Merge*
from Apps, test, then merge to production.

## Test checklist (staging)

1. Two confirmed MOs, same product/BOM, nothing started → tick both → Merge →
   one MO remains, chatter shows "Merged from the Shop Floor".
2. Different products → Merge → Odoo error, nothing changed.
3. One MO with a started work order → Merge → Odoo error.
4. On a work center tab: tick a work order card → the bar counts its MO.
5. Clicking the tick box must NOT start the work order.
