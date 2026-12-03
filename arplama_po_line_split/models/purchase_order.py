from odoo import _, models
from odoo.exceptions import UserError


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    def action_open_split_wizard(self):
        self.ensure_one()
        if self.state not in ("draft", "sent"):
            raise UserError(_("Lines can only be split on an RFQ (draft or sent)."))
        product_lines = self.order_line.filtered(
            lambda l: not l.display_type and l.product_id and l.product_qty > 0
        )
        if not product_lines:
            raise UserError(_("There are no product lines to split."))

        wizard = self.env["purchase.order.split.wizard"].create({
            "order_id": self.id,
            "line_ids": [
                (0, 0, {
                    "po_line_id": line.id,
                    "split_qty": 0.0,
                    "new_date_planned": line.date_planned,
                })
                for line in product_lines
            ],
        })
        return {
            "type": "ir.actions.act_window",
            "name": _("Split lines"),
            "res_model": "purchase.order.split.wizard",
            "res_id": wizard.id,
            "view_mode": "form",
            "target": "new",
        }
