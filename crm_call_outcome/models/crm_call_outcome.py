from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

CALL_STATUS = [
    ("connected", "Connected"),
    ("voicemail", "Voice mail"),
]

DISPOSITION = [
    ("not_interested", "Not interested"),
    ("right_person_absent", "Right person not in the office"),
    ("callback_requested", "Request to call back"),
]


class CrmCallOutcome(models.Model):
    _name = "crm.call.outcome"
    _description = "Call Outcome"
    _order = "call_date desc, id desc"

    # A call is logged either on a lead/opportunity or directly on a contact.
    lead_id = fields.Many2one(
        "crm.lead", string="Lead/Opportunity",
        ondelete="cascade", index=True,
    )
    partner_id = fields.Many2one(
        "res.partner", string="Customer",
        compute="_compute_partner_id", store=True, readonly=False,
        precompute=True, index=True, ondelete="cascade",
    )
    team_id = fields.Many2one(
        "crm.team", string="Sales Team",
        related="lead_id.team_id", store=True, index=True,
    )
    company_id = fields.Many2one(
        "res.company", string="Company",
        compute="_compute_company_id", store=True, readonly=False,
        precompute=True, index=True,
    )
    stage_id = fields.Many2one(
        "crm.stage", string="Stage at call",
        related="lead_id.stage_id", store=True,
    )
    user_id = fields.Many2one(
        "res.users", string="Caller", required=True, index=True,
        default=lambda self: self.env.user,
    )
    call_date = fields.Datetime(
        string="Call Date", required=True, index=True,
        default=fields.Datetime.now,
    )
    call_status = fields.Selection(CALL_STATUS, string="Call status", required=True)
    disposition = fields.Selection(DISPOSITION, string="Outcome")
    feedback = fields.Text(string="Feedback")

    # Constant 1: gives a clean "Calls" sum measure in pivot/graph views.
    call_count = fields.Integer(string="Calls", default=1, readonly=True)

    @api.depends("lead_id.partner_id")
    def _compute_partner_id(self):
        for rec in self:
            if rec.lead_id:
                rec.partner_id = rec.lead_id.partner_id

    @api.depends("lead_id.company_id")
    def _compute_company_id(self):
        for rec in self:
            if rec.lead_id:
                rec.company_id = rec.lead_id.company_id
            elif not rec.company_id:
                rec.company_id = self.env.company

    @api.constrains("lead_id", "partner_id")
    def _check_target(self):
        for rec in self:
            if not rec.lead_id and not rec.partner_id:
                raise ValidationError(
                    _("A call outcome needs a lead/opportunity or a contact.")
                )

    def _compute_display_name(self):
        for rec in self:
            date = fields.Datetime.to_string(rec.call_date) or ""
            target = rec.lead_id or rec.partner_id
            rec.display_name = f"{target.display_name} · {date[:16]}"
