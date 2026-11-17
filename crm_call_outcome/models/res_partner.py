from odoo import fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    call_outcome_count = fields.Integer(
        string="Calls Logged", compute="_compute_call_outcome_count",
    )

    def _call_outcome_domain(self):
        # A company shows the calls of its contacts too (and of their leads).
        return [("partner_id", "child_of", self.ids)]

    def _compute_call_outcome_count(self):
        CallOutcome = self.env["crm.call.outcome"]
        for partner in self:
            partner.call_outcome_count = (
                CallOutcome.search_count(partner._call_outcome_domain())
                if partner.id else 0
            )

    def action_view_call_outcomes(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Call Outcomes",
            "res_model": "crm.call.outcome",
            "view_mode": "list,form,pivot,graph",
            "domain": self._call_outcome_domain(),
            "context": {"default_partner_id": self.id},
        }
