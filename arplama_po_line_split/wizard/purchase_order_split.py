from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools.float_utils import float_compare, float_is_zero


class PurchaseOrderSplitWizard(models.TransientModel):
    _name = "purchase.order.split.wizard"
    _description = "Split purchase order lines"

    order_id = fields.Many2one("purchase.order", required=True, readonly=True)
    line_ids = fields.One2many("purchase.order.split.wizard.line", "wizard_id")

    def action_split(self):
        self.ensure_one()
        order = self.order_id
        if order.state not in ("draft", "sent"):
            raise UserError(_("Lines can only be split on an RFQ (draft or sent)."))

        to_split = self.line_ids.filtered(
            lambda w: not float_is_zero(w.split_qty, precision_rounding=w.product_uom_id.rounding or 0.001)
        )
        if not to_split:
            raise UserError(_("Enter a quantity to split on at least one line."))

        for wline in to_split:
            line = wline.po_line_id
            # Keep the prices and dates the user set: changing product_qty can
            # make Odoo recompute price_unit / date_planned from vendor pricelists.
            keep = {
                "price_unit": line.price_unit,
                "discount": line.discount,
                "date_planned": line.date_planned,
                "name": line.name,
            }
            remaining = line.product_qty - wline.split_qty

            line.product_qty = remaining
            line.write(keep)

            new_line = line.copy({
                "order_id": order.id,
                "product_qty": wline.split_qty,
                "sequence": line.sequence,
            })
            new_line.write(dict(keep, date_planned=wline.new_date_planned or line.date_planned))

            order.message_post(body=_(
                "Line split: %(product)s %(old)s → %(rest)s + %(split)s %(uom)s",
                product=line.product_id.display_name,
                old=wline.product_qty,
                rest=remaining,
                split=wline.split_qty,
                uom=line.product_uom_id.name,
            ))
        return {"type": "ir.actions.act_window_close"}


class PurchaseOrderSplitWizardLine(models.TransientModel):
    _name = "purchase.order.split.wizard.line"
    _description = "Split purchase order line"

    wizard_id = fields.Many2one("purchase.order.split.wizard", required=True, ondelete="cascade")
    po_line_id = fields.Many2one("purchase.order.line", required=True, readonly=True)
    product_id = fields.Many2one(related="po_line_id.product_id")
    name = fields.Text(related="po_line_id.name")
    product_qty = fields.Float(related="po_line_id.product_qty", string="Current qty")
    product_uom_id = fields.Many2one(related="po_line_id.product_uom_id", string="UoM")
    date_planned = fields.Datetime(related="po_line_id.date_planned", string="Current date")
    split_qty = fields.Float("Qty to split off", digits="Product Unit")
    remaining_qty = fields.Float("Remaining qty", compute="_compute_remaining_qty", digits="Product Unit")
    new_date_planned = fields.Datetime("Date for new line")

    @api.depends("product_qty", "split_qty")
    def _compute_remaining_qty(self):
        for rec in self:
            rec.remaining_qty = rec.product_qty - rec.split_qty

    @api.constrains("split_qty")
    def _check_split_qty(self):
        for rec in self:
            rounding = rec.product_uom_id.rounding or 0.001
            if float_compare(rec.split_qty, 0.0, precision_rounding=rounding) < 0:
                raise ValidationError(_("The quantity to split off cannot be negative."))
            if not float_is_zero(rec.split_qty, precision_rounding=rounding) and \
                    float_compare(rec.split_qty, rec.product_qty, precision_rounding=rounding) >= 0:
                raise ValidationError(_(
                    "%(product)s: the quantity to split off must be lower than the current quantity (%(qty)s).",
                    product=rec.product_id.display_name, qty=rec.product_qty,
                ))
