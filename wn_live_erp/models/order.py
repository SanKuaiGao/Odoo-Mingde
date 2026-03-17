import base64
import csv
import io
from datetime import datetime

from odoo import _, api, fields, models
from odoo.exceptions import UserError

from ..services.tracking_service import TrackingService


TRACKING_SELECTION = [
    ("pending", "Pending"),
    ("in_transit", "In Transit"),
    ("delivered", "Delivered"),
    ("exception", "Exception"),
    ("other", "Other"),
]

ORDER_STATE = [
    ("draft", "Draft"),
    ("imported", "Imported"),
    ("ready", "Ready to Ship"),
    ("shipped", "Shipped"),
    ("done", "Done"),
    ("cancel", "Cancelled"),
]


class WnLiveOrder(models.Model):
    _name = "wn.live.order"
    _description = "Whatnot Live Order"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "order_date desc, id desc"

    name = fields.Char(required=True, tracking=True)
    buyer_id = fields.Char(index=True, tracking=True)
    buyer_name = fields.Char()
    buyer_email = fields.Char()
    item_name = fields.Char(required=True)
    sku = fields.Char(required=True, index=True, tracking=True)
    size = fields.Char()
    quantity = fields.Integer(default=1)
    order_date = fields.Datetime(default=fields.Datetime.now, index=True)
    warehouse_id = fields.Many2one("wn.warehouse", tracking=True)
    supplier_id = fields.Many2one(related="warehouse_id.supplier_id", store=True)
    cost_amount = fields.Float(required=True)
    sale_amount = fields.Float(required=True)
    profit_amount = fields.Float(compute="_compute_profit", store=True)
    profit_margin = fields.Float(compute="_compute_profit", store=True)
    currency_id = fields.Many2one("res.currency", default=lambda self: self.env.company.currency_id.id)

    street = fields.Char()
    street2 = fields.Char()
    city = fields.Char()
    state = fields.Char()
    zip = fields.Char()
    country_code = fields.Char(default="US")

    tracking_number = fields.Char(index=True, tracking=True)
    tracking_status = fields.Selection(TRACKING_SELECTION, default="pending", tracking=True)
    tracking_message = fields.Char()
    tracking_payload = fields.Text()
    last_tracking_sync = fields.Datetime()
    is_tracking_exception = fields.Boolean(compute="_compute_exception")

    state_flow = fields.Selection(ORDER_STATE, default="imported", tracking=True)
    note = fields.Text()

    _sql_constraints = [
        ("wn_live_order_name_uniq", "unique(name)", "Order reference must be unique."),
    ]

    @api.depends("cost_amount", "sale_amount")
    def _compute_profit(self):
        for order in self:
            order.profit_amount = order.sale_amount - order.cost_amount
            order.profit_margin = (order.profit_amount / order.sale_amount * 100.0) if order.sale_amount else 0.0

    @api.depends("tracking_status")
    def _compute_exception(self):
        for order in self:
            order.is_tracking_exception = order.tracking_status == "exception"

    def action_refresh_tracking(self):
        param = self.env["ir.config_parameter"].sudo()
        service = TrackingService(
            carrier=param.get_param("wn_live_erp.tracking_carrier", "usps"),
            api_key=param.get_param("wn_live_erp.tracking_api_key"),
            base_url=param.get_param("wn_live_erp.tracking_base_url"),
        )
        for order in self:
            result = service.fetch_status(order.tracking_number)
            normalized = result.get("status", "pending")
            if normalized not in dict(TRACKING_SELECTION):
                normalized = "other"
            order.write({
                "tracking_status": normalized,
                "tracking_message": result.get("message"),
                "tracking_payload": str(result.get("raw_payload", "")),
                "last_tracking_sync": fields.Datetime.now(),
            })
        return True

    @api.model
    def cron_refresh_tracking(self, limit=200):
        orders = self.search([
            ("tracking_number", "!=", False),
            ("tracking_status", "in", ["pending", "in_transit", "exception", "other"]),
        ], limit=limit)
        orders.action_refresh_tracking()
        return True

    @api.model
    def _find_or_create_warehouse(self, code):
        if not code:
            return False
        warehouse = self.env["wn.warehouse"].search([("code", "=", code)], limit=1)
        if warehouse:
            return warehouse
        return self.env["wn.warehouse"].create({"name": code, "code": code})

    @api.model
    def import_orders_from_file(self, file_content, filename="import.csv"):
        if not file_content:
            raise UserError(_("Please upload a file first."))

        raw = base64.b64decode(file_content)
        if filename.lower().endswith(".csv"):
            text = raw.decode("utf-8-sig")
            rows = list(csv.DictReader(io.StringIO(text)))
        else:
            raise UserError(_("This starter module currently supports CSV import. Extend it with openpyxl for Excel support."))

        created = 0
        updated = 0
        for row in rows:
            ref = row.get("OrderRef") or row.get("order_id") or row.get("id")
            if not ref:
                continue
            order_date = row.get("OrderDate") or row.get("date")
            parsed_date = fields.Datetime.now()
            if order_date:
                for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%m/%d/%Y %H:%M", "%m/%d/%Y"):
                    try:
                        parsed_date = datetime.strptime(order_date, fmt)
                        break
                    except Exception:
                        continue

            vals = {
                "name": ref,
                "buyer_id": row.get("BuyerID") or row.get("buyer_id"),
                "buyer_name": row.get("BuyerName") or row.get("buyer_name"),
                "buyer_email": row.get("BuyerEmail") or row.get("buyer_email"),
                "item_name": row.get("ITEM") or row.get("item_name") or row.get("title") or ref,
                "sku": row.get("SKU") or row.get("sku") or "UNKNOWN",
                "size": row.get("Size") or row.get("size"),
                "quantity": int(float(row.get("Quantity") or row.get("qty") or 1)),
                "cost_amount": float(row.get("Cost") or row.get("cost") or 0.0),
                "sale_amount": float(row.get("Price") or row.get("sale_amount") or row.get("sale") or 0.0),
                "warehouse_id": self._find_or_create_warehouse(row.get("Warehouse") or row.get("warehouse") or row.get("Supplier")) .id if (row.get("Warehouse") or row.get("warehouse") or row.get("Supplier")) else False,
                "tracking_number": row.get("Tracking") or row.get("tracking"),
                "street": row.get("Street") or row.get("street"),
                "street2": row.get("Street2") or row.get("street2"),
                "city": row.get("City") or row.get("city"),
                "state": row.get("State") or row.get("state"),
                "zip": row.get("Zip") or row.get("zip"),
                "country_code": row.get("Country") or row.get("country") or "US",
                "order_date": parsed_date,
                "state_flow": "imported",
            }
            existing = self.search([("name", "=", ref)], limit=1)
            if existing:
                existing.write(vals)
                updated += 1
            else:
                self.create(vals)
                created += 1
        return {"created": created, "updated": updated, "total": created + updated}

    def action_print_packing_slip(self):
        return self.env.ref("wn_live_erp.action_report_packing_slip").report_action(self)
