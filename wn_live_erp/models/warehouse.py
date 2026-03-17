from odoo import api, fields, models


class WnWarehouse(models.Model):
    _name = "wn.warehouse"
    _description = "Supplier Warehouse"
    _order = "code, name"

    name = fields.Char(required=True)
    code = fields.Char(required=True, index=True)
    supplier_id = fields.Many2one("res.partner", domain=[("supplier_rank", ">", 0)])
    active = fields.Boolean(default=True)
    notes = fields.Text()
    order_ids = fields.One2many("wn.live.order", "warehouse_id")
    order_count = fields.Integer(compute="_compute_metrics")
    total_cost = fields.Float(compute="_compute_metrics")
    total_profit = fields.Float(compute="_compute_metrics")
    avg_cost = fields.Float(compute="_compute_metrics")

    _sql_constraints = [
        ("wn_warehouse_code_uniq", "unique(code)", "Warehouse code must be unique."),
    ]

    @api.depends("order_ids.cost_amount", "order_ids.profit_amount")
    def _compute_metrics(self):
        for warehouse in self:
            orders = warehouse.order_ids
            warehouse.order_count = len(orders)
            warehouse.total_cost = sum(orders.mapped("cost_amount"))
            warehouse.total_profit = sum(orders.mapped("profit_amount"))
            warehouse.avg_cost = warehouse.total_cost / warehouse.order_count if warehouse.order_count else 0.0
