# Flipkart E-Commerce Analytics & Live Dashboard

An end-to-end data analytics pipeline and interactive web application analyzing **100,000+ Flipkart e-commerce products** across pricing, discounting, brand performance, and inventory health.

## Architecture & Workflow
1. **Data Engineering & Cleaning (Python / Pandas):** Flattened raw product datasets, standardized schemas across 3 tables (`category_catalog`, `seller_performance`, `flipkart_other_products`), handled missing values, and engineered pricing/rating features.
2. **Relational Database & SQL Analysis (Microsoft SQL Server / SSMS 22):** Bulk-loaded 100,000 rows into `flipkart_analytics` and wrote 15 business queries covering price-tier segmentation, top-N rankings (CTEs & window functions), seller stockouts, and cross-catalog unions.
3. **Exploratory Visualization (Seaborn / Matplotlib):** Generated 6 publication-ready static charts for pricing, discount distribution, brand share, stock health, and numeric correlations.
4. **Interactive BI Dashboard with Live Write-Back (Streamlit / Plotly / SQLAlchemy):** Built a 4-page web app connected directly to SQL Server with dynamic filtering, regional fulfillment hub mapping, and a validated form that inserts new products directly into SSMS 22.

## Tech Stack
* **Languages:** Python, T-SQL
* **Database:** Microsoft SQL Server (SSMS 22)
* **Libraries:** Pandas, SQLAlchemy, Pyodbc, Plotly, Seaborn, Matplotlib, Streamlit

## Dashboard Preview
* **Executive Overview:** Real-time KPIs, category volume, discount distribution, top brands, and stock status.
* **Deep-Dive Analytics:** Price-tier segmentation, sub-category discount leaders, and price vs. rating scatter plots.
* **India Fulfillment Hub Map:** Interactive geospatial view mapping sellers to major Indian e-commerce hubs *(note: seller locations are deterministically mapped to major fulfillment hubs for regional visualization purposes)*.
* **Live SQL Write-Back (`Add New Product`):** Enforces strict category/sub-category constraints, auto-calculates discount metrics, executes parameterized `INSERT` statements into SQL Server, and refreshes all visuals in real time.

## How to Run Locally
1. Clone the repository:
   ```bash
   git clone [https://github.com/YOUR_USERNAME/flipkart-analysis.git](https://github.com/YOUR_USERNAME/flipkart-analysis.git)
   cd flipkart-analysis

## Datasets
Due to GitHub's file size limits, the full 100,000-row datasets are hosted externally:
* [Download Cleaned Datasets (Google Drive)](https://drive.google.com/drive/folders/1PcocWwwbT26mw-lBzfJiylGS-FW7fue0?usp=drive_link)

## Import Code
 ```python
import pandas as pd
pd.read_csv(r"C:\flipkart_data\other_products_cleaned.csv").head(100).to_csv("sample_other_products.csv", index=False)
```
