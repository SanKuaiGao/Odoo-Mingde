from odoo import fields, models


class WnImportOrdersWizard(models.TransientModel):
    _name = "wn.import.orders.wizard"
    _description = "Import Live Orders"

    upload_file = fields.Binary(required=True)
    filename = fields.Char(required=True)

    def action_import(self):
        result = self.env["wn.live.order"].import_orders_from_file(self.upload_file, self.filename)
        message = f"Imported {result['total']} rows. Created: {result['created']}, Updated: {result['updated']}"
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": "Import completed",
                "message": message,
                "sticky": False,
                "type": "success",
            },
        }
