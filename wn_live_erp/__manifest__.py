{
    "name": "Whatnot Live ERP",
    "version": "19.0.1.0.0",
    "summary": "Live-commerce ERP for Whatnot order import, tracking, profitability and warehouse routing",
    "author": "OpenAI",
    "license": "LGPL-3",
    "depends": ["base", "mail", "sale_management", "stock", "purchase", "web"],
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "data/cron.xml",
        "views/warehouse_views.xml",
        "views/order_views.xml",
        "views/profit_views.xml",
        "wizard/import_views.xml",
        "report/packing_slip_report.xml",
        "report/report_actions.xml"
    ],
    "application": True,
    "installable": True,
}
