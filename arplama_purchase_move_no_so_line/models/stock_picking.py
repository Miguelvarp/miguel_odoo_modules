import logging

from odoo import _, models

from .sale_order_line import DROP_CTX_KEY

_logger = logging.getLogger(__name__)


class StockPicking(models.Model):
    _inherit = "stock.picking"

    def _action_done(self):
        # Moves that come from a purchase order and are not linked to a
        # sale order line yet. Dropship moves already have a sale line,
        # so they are excluded here and keep the standard behaviour.
        purchase_moves = self.move_ids.filtered(
            lambda m: m.purchase_line_id and not m.sale_line_id
        )

        res = super()._action_done()

        if not purchase_moves:
            return res

        # Lines that sale_stock just created for those moves:
        # 0 ordered, not invoiced.
        extra_lines = purchase_moves.sale_line_id.filtered(
            lambda line: not line.display_type
            and line.product_uom_qty == 0
            and not line.invoice_lines
        )
        if not extra_lines:
            return res

        moves_to_unlink = purchase_moves.filtered(
            lambda m: m.sale_line_id in extra_lines
        )
        for order in extra_lines.order_id:
            order_lines = extra_lines.filtered(lambda line: line.order_id == order)
            pickings = moves_to_unlink.filtered(
                lambda m: m.sale_line_id in order_lines
            ).picking_id
            order.message_post(
                body=_(
                    "Extra line(s) for %(products)s not added: transfer "
                    "%(pickings)s belongs to a purchase order, not to this "
                    "sale order.",
                    products=", ".join(order_lines.product_id.mapped("display_name")),
                    pickings=", ".join(pickings.mapped("name")),
                )
            )
            _logger.info(
                "Removed extra SO lines %s on %s created by purchase transfer(s) %s",
                order_lines.ids, order.name, pickings.mapped("name"),
            )

        moves_to_unlink.write({"sale_line_id": False})
        extra_lines.with_context(**{DROP_CTX_KEY: extra_lines.ids}).unlink()
        return res
