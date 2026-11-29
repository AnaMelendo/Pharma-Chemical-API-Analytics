import sqlite3
from pathlib import Path
import pandas as pd

# 1. Load raw data
dim_apis = pd.read_csv("01_data_raw/dim_apis.csv")
dim_suppliers = pd.read_csv("01_data_raw/dim_intermediates_suppliers.csv")
fact_campaigns = pd.read_csv("01_data_raw/fact_synthesis_campaigns.csv")
fact_lims = pd.read_csv("01_data_raw/fact_analytical_control_lims.csv")

# 2. Data evaluation
print("Duplicates in LIMS:", fact_lims.duplicated(subset=["analysis_id", "api_batch"]).sum()) # Check for duplicates
print("Nulls per column in LIMS:\n", fact_lims.isna().sum()) # Check for null values
print("Nulls per column in Campaigns:\n", fact_campaigns.isna().sum())
print("\nStatistical summary (to detect anomalous data):")
print(fact_lims[["hplc_purity_pct", "kf_moisture_pct", "impurity_ppm"]].describe().round(2))
print("Batches in LIMS without an associated campaign:\n", (~fact_lims["api_batch"].isin(fact_campaigns["api_batch"])).sum())
print(fact_lims.dtypes) # Data types of each column


# 3. Duplicate cleaning and missing data flagging
fact_lims = fact_lims.drop_duplicates(subset=["analysis_id", "api_batch"], keep="first")
fact_lims["kf_record_status"] = fact_lims["kf_moisture_pct"].notna().map({True: "Complete", False: "Missing Data"})


# 4. Save the 4 clean tables into 02_data_clean
dim_apis.to_csv("02_data_clean/dim_apis.csv", index=False)
dim_suppliers.to_csv("02_data_clean/dim_intermediates_suppliers.csv", index=False)
fact_campaigns.to_csv("02_data_clean/fact_synthesis_campaigns.csv", index=False)
fact_lims.to_csv("02_data_clean/fact_analytical_control_lims.csv", index=False)


# 5. Load into SQLite and execute SQL query
conn = sqlite3.connect(":memory:") # Create a temporary SQLite database in RAM
# Dump each DataFrame as an SQL table inside that database
dim_apis.to_sql("dim_apis", conn, index=False)
dim_suppliers.to_sql("dim_suppliers", conn, index=False)
fact_campaigns.to_sql("fact_campaigns", conn, index=False)
fact_lims.to_sql("fact_lims", conn, index=False)

# Identify which API-supplier pairs have the highest number of rejected batches
sql_query = """
SELECT 
    a.api_name,
    p.supplier,
    COUNT(c.api_batch) AS total_batches,
    ROUND(AVG(c.actual_yield_pct), 2) AS avg_yield_pct,
    ROUND(AVG(l.hplc_purity_pct), 3) AS avg_hplc_purity,
    SUM(CASE 
        WHEN l.hplc_purity_pct < a.min_hplc_purity OR l.impurity_ppm > a.max_impurity_ppm 
        THEN 1 ELSE 0 
    END) AS rejected_batches
FROM fact_campaigns c
JOIN dim_apis a ON c.api_id = a.api_id
JOIN dim_suppliers p ON c.intermediate_id = p.intermediate_id
JOIN fact_lims l ON c.api_batch = l.api_batch
GROUP BY a.api_name, p.supplier
ORDER BY rejected_batches DESC;
"""

# Save the SQL query text into an independent .sql file inside 03_SQL_queries
Path("03_SQL_queries/supplier_quality_analysis.sql").write_text(sql_query.strip())
# .strip() removes leading and trailing line breaks around """

sql_result = pd.read_sql_query(sql_query, conn) # Save the SQL query result
print(sql_result.to_string(index=False))
conn.close()
