from odoo import models

# Context key holding the ids of the extra SO lines this module is allowed
# to delete, even though their sale order is confirmed.
DROP_CTX_KEY = "arplama_drop_extra_so_line_ids"


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    def _check_line_unlink(self):
        """Allow deleting only the lines that stock.picking marked as
        unwanted extra lines (see stock_picking.py). Every other line
        keeps the standard protection."""
        lines = super()._check_line_unlink()
        allowed_ids = set(self.env.context.get(DROP_CTX_KEY) or [])
        if allowed_ids:
            lines = lines.filtered(lambda line: line.id not in allowed_ids)
        return lines
