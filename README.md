# Whatnot Live ERP - Odoo 19 starter project

This is a starter Odoo 19 custom addon built from the requirements in the uploaded document. It covers:

- live order import from CSV
- warehouse routing by SKU/warehouse code
- tracking status refresh service abstraction
- profitability fields and reporting view
- packing slip PDF report
- cron job for tracking refresh
- Odoo deployment starter with Docker + PostgreSQL

## Folder structure

- `wn_live_erp/`: Odoo custom addon
- `deploy/`: Docker deployment starter files

## Quick start

1. Copy `wn_live_erp/` into your Odoo custom addons path.
2. Start Odoo 19 with PostgreSQL.
3. Update apps list.
4. Install **Whatnot Live ERP**.
5. Open **Whatnot ERP > Import Orders** and upload a CSV.

## CSV columns supported

Recommended headers:

```csv
OrderRef,OrderDate,BuyerID,BuyerName,BuyerEmail,ITEM,SKU,Size,Quantity,Cost,Price,Warehouse,Tracking,Street,Street2,City,State,Zip,Country
```

## Important notes

- The requirement document mentions both USPS and UPS. This project uses a carrier-agnostic `TrackingService` so you can connect either API later.
- Excel import is not fully implemented yet; the current wizard supports CSV. Add `openpyxl` support to extend `.xlsx` handling.
- Label PDF generation is scaffolded as a packing slip report. Shipping label rendering usually requires a carrier API response (ZPL/PDF) and a dedicated print flow.
- For production, configure backups, HTTPS, object storage, secrets management, and monitoring.

## Next recommended implementation steps

1. Add full XLSX import using `openpyxl`.
2. Add SKU-to-warehouse routing rules table.
3. Replace placeholder tracking service with real USPS/UPS OAuth/API logic.
4. Build dashboard cards using Owl or Odoo dashboard views.
5. Add role-based menus for operator vs. manager.
6. Add profit statistics by day/week/month with dedicated SQL/materialized views.
7. Add packing slip batching and shipping label download.

## Licensing

Starter code provided for customization.
# Odoo-Mingde
