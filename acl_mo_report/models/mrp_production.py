from collections import defaultdict

from odoo import models

# Companies that get the ACL layout: comma-separated res.company ids in the
# system parameter below. Default "2" = A.C.L Polyester in production.
ACL_COMPANY_PARAM = "acl_mo_report.company_ids"
ACL_COMPANY_DEFAULT = "2"


class MrpProduction(models.Model):
    _inherit = "mrp.production"

    def _acl_report_use_layout(self):
        self.ensure_one()
        raw = self.env["ir.config_parameter"].sudo().get_param(ACL_COMPANY_PARAM, ACL_COMPANY_DEFAULT)
        ids = {int(x) for x in raw.split(",") if x.strip().isdigit()}
        return self.company_id.id in ids

    def _acl_report_tree(self):
        """Return [(level, mo), ...] for this MO and every MO below it, depth-first.

        Every MO of a production chain carries arp_main_mo_id = the main MO, and
        its `origin` holds the reference of the MO that generated it (its direct
        parent). We rebuild the levels from that. Printing a child MO shows that
        MO as level 0 with only its own sub-tree.
        """
        self.ensure_one()
        main = self.arp_main_mo_id or self
        family = self.search([
            ("arp_main_mo_id", "=", main.id),
            ("state", "!=", "cancel"),
        ])
        children_by_parent_ref = defaultdict(list)
        for mo in family:
            # origin can list several refs ("A, B") when procurements were merged
            for ref in (mo.origin or "").split(","):
                ref = ref.strip()
                if ref:
                    children_by_parent_ref[ref].append(mo)

        rows, seen = [], set()

        def walk(mo, level):
            if mo.id in seen:  # guard against loops / double-listed merges
                return
            seen.add(mo.id)
            rows.append((level, mo))
            for child in sorted(children_by_parent_ref.get(mo.name, []), key=lambda m: m.id):
                walk(child, level + 1)

        walk(self, 0)
        return rows
