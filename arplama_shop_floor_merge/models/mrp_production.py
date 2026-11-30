from odoo import _, api, models
from odoo.exceptions import UserError


class MrpProduction(models.Model):
    _inherit = "mrp.production"

    @api.model
    def arp_shop_floor_merge(self, production_ids):
        """Merge the MOs selected on the Shop Floor into one MO.

        Uses Odoo's standard ``action_merge`` (the same as Manufacturing ->
        list view -> Actions -> Merge), so all standard checks apply:
        same product / BOM / operation type / company, no work started,
        not done or cancelled. Any violation is raised as a UserError and
        shown to the operator; nothing is changed in that case.
        """
        productions = self.browse(production_ids).exists()
        if len(productions) < 2:
            raise UserError(_("Select at least two manufacturing orders to merge."))
        if not hasattr(productions, "action_merge"):
            raise UserError(_("Merging manufacturing orders is not available in this Odoo version."))
        names = ", ".join(productions.mapped("name"))
        result = productions.action_merge()
        merged_id = isinstance(result, dict) and result.get("res_id") or False
        merged = self.browse(merged_id).exists() if merged_id else self.browse()
        if merged:
            merged.message_post(body=_("Merged from the Shop Floor: %s", names))
        return {
            "merged_id": merged.id or False,
            "merged_name": merged.name or False,
        }
