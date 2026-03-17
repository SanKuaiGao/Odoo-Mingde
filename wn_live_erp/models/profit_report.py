from odoo import api, fields, models


class WnProfitReport(models.Model):
    _name = "wn.profit.report"
    _description = "Profit Snapshot"
    _auto = False
    _rec_name = "period_date"
    _order = "period_date desc"

    period_date = fields.Date(readonly=True)
    warehouse_id = fields.Many2one("wn.warehouse", readonly=True)
    order_count = fields.Integer(readonly=True)
    total_cost = fields.Float(readonly=True)
    total_sales = fields.Float(readonly=True)
    total_profit = fields.Float(readonly=True)
    avg_margin = fields.Float(readonly=True)

    def init(self):
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW wn_profit_report AS (
                SELECT
                    row_number() OVER () AS id,
                    date(order_date) AS period_date,
                    warehouse_id,
                    COUNT(*) AS order_count,
                    COALESCE(SUM(cost_amount), 0) AS total_cost,
                    COALESCE(SUM(sale_amount), 0) AS total_sales,
                    COALESCE(SUM(profit_amount), 0) AS total_profit,
                    CASE WHEN COALESCE(SUM(sale_amount), 0) = 0 THEN 0
                         ELSE COALESCE(SUM(profit_amount), 0) / NULLIF(SUM(sale_amount), 0) * 100
                    END AS avg_margin
                FROM wn_live_order
                GROUP BY date(order_date), warehouse_id
            )
        """)

    @api.model
    def get_dashboard_metrics(self, date_from=False, date_to=False, warehouse_id=False):
        domain = []
        if date_from:
            domain.append(("order_date", ">=", date_from))
        if date_to:
            domain.append(("order_date", "<=", date_to))
        if warehouse_id:
            domain.append(("warehouse_id", "=", warehouse_id))

        orders = self.env["wn.live.order"].search(domain)
        total_cost = sum(orders.mapped("cost_amount"))
        total_sales = sum(orders.mapped("sale_amount"))
        total_profit = sum(orders.mapped("profit_amount"))
        count = len(orders)
        return {
            "order_count": count,
            "total_cost": total_cost,
            "total_sales": total_sales,
            "total_profit": total_profit,
            "avg_margin": (total_profit / total_sales * 100.0) if total_sales else 0.0,
        }
