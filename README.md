# Saanjh Pharmacy Performance Dashboard

**EdVyro Healthcare/Pharmacy Data Analytics – Task 2**  
Interactive Streamlit dashboard + one-page performance summary.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deliverables
- `app.py` – interactive dashboard with branch, category, product-type and month filters.
- `reports/pharmacy_performance_summary.pdf` – one-page performance summary.
- `reports/pharmacy_performance_summary.docx` – editable summary.
- `pharmacy_kpi_workbook_completed.xlsx` – completed KPI and validation sheets.
- `data/pharmacy_sales_clean.csv` – cleaned KPI-ready dataset.
- `data/pharmacy_sales_raw.csv` and `data/product_master.csv` – source files retained for audit.

## Dataset and validation
The source pack describes six fictional Saanjh pharmacies, 30 products and 14 months (September 2025–October 2026), with 2,520 source rows.

Validation results:
- 9 rows have unit cost above selling price. Retained because this can represent below-cost pricing; flagged for review.
- 6 negative-unit rows. Excluded from sales KPIs because no return/adjustment indicator is supplied; raw rows retained.
- 12 blank categories. Filled from `product_master.csv` using `product_id`.
- 8 revenue mismatches greater than ₹1. Revenue recalculated as `units_sold × selling_price_inr`.
- 0 out-of-period months and 0 duplicate month/branch/product keys.

## KPI definitions
- Revenue = sum of validated units × selling price.
- Cost of goods sold = sum of validated units × unit cost.
- Gross margin = (revenue − cost of goods sold) / revenue.
- Growth = October 2026 revenue compared with October 2025 revenue.
- Product contribution = product revenue / total revenue.
- Stock priority = historical stockout days considered alongside units sold; it is a review signal, not a forecast.

## Headline results (all branches)
- Revenue: ₹6,975,325
- Gross margin: 27.7%
- October year-on-year revenue growth: 24.7%
- Generic unit share: 71.1%
- Generic gross margin: 35.8%; branded gross margin: 19.3%
- Top 10 product revenue share: 58.8%

## Important limitation
All entities and values in the source pack are fictional training data. This project reports operational sales and inventory metrics only and does not make medical, efficacy, safety or patient-outcome claims.
