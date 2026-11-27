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

        Parent -> child links come from Odoo's own production groups
        (`_get_children()`, the same link behind the "Child MO" smart button).
        `origin` can't be used: on ACL chains every MO carries the sale order
        there, not its parent MO.

        Safety net when printing the main MO: any MO of the chain
        (arp_main_mo_id = main) the walk didn't reach is listed at level 1, so
        nothing silently drops off the print. Printing a child MO shows that MO
        as level 0 with only its own sub-tree.
        """
        self.ensure_one()
        rows, seen = [], set()

        def walk(mo, level):
            if mo.id in seen:  # guard against loops / merged procurements
                return
            seen.add(mo.id)
            rows.append((level, mo))
            children = mo._get_children().filtered(lambda m: m.state != "cancel")
            for child in children.sorted("id"):
                walk(child, level + 1)

        walk(self, 0)

        main = self.arp_main_mo_id or self
        if main == self:
            orphans = self.search([
                ("arp_main_mo_id", "=", main.id),
                ("state", "!=", "cancel"),
                ("id", "not in", list(seen)),
            ], order="id")
            for mo in orphans:
                walk(mo, 1)
        return rows
