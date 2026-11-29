import pandas as pd
import numpy as np

np.random.seed(42)

# 1. Table: Active Pharmaceutical Ingredients (APIs)
dim_apis = pd.DataFrame({
    "api_id": ["API-101", "API-102", "API-103", "API-104", "API-105"],
    "api_name": ["Atorvastatin Calcium", "Sitagliptin Phosphate", "Dapagliflozin", "Apixaban", "Duloxetine HCl"],
    "theoretical_yield_pct": [82.0, 86.5, 78.0, 80.5, 88.0],
    "min_hplc_purity": [99.0, 99.2, 98.8, 99.1, 99.0],
    "max_impurity_ppm": [15.0, 10.0, 20.0, 12.0, 15.0],
    "value_eur_kg": [1450.0, 2100.0, 2850.0, 3200.0, 1180.0]
})
dim_apis.to_csv("01_data_raw/dim_apis.csv", index=False)


# 2. Table: Chemical Intermediates and Suppliers
dim_suppliers = pd.DataFrame({
    "intermediate_id": ["INT-01", "INT-02", "INT-03", "INT-04", "INT-05", "INT-06"],
    "intermediate_name": [
        "ATS-9 (tert-Butyl diketone)",            # Atorvastatin intermediate
        "Boc-protected beta-amino acid",          # Sitagliptin intermediate
        "Silylated D-gluconolactone",             # Dapagliflozin intermediate
        "p-Methoxyphenylhydrazone chloride",      # Apixaban intermediate
        "N-Methyl-3-(1-naphthyloxy)propanamine",  # Duloxetine intermediate
        "ATS-9_Alt (tert-Butyl diketone)"         # Alternative supplier for Atorvastatin
    ],
    "supplier": ["A", "B", "C", "D", "E", "F"],
    "country": ["Germany", "Spain", "Germany", "India", "Italy", "India"],
    "gmp_audit": ["Approved", "Approved", "Approved", "Conditional", "Approved", "Conditional"],
    "lead_time_days": [12, 7, 10, 35, 14, 38]
})
dim_suppliers.to_csv("01_data_raw/dim_intermediates_suppliers.csv", index=False)


# 3. Table: Synthesis Campaigns (Manufacturing / MES) - 15,000 batches
n_batches = 15000
dates = pd.date_range(start="2024-01-01", end="2026-10-31", freq="h")
sampled_dates = np.random.choice(dates, size=n_batches) # When each batch finished synthesizing, a random date is assigned

selected_apis = np.random.choice(dim_apis["api_id"], size=n_batches, p=[0.30, 0.25, 0.15, 0.15, 0.15]) # % API in each batch
cleanrooms = np.random.choice(["Cleanroom_A", "Cleanroom_B", "Cleanroom_C", "Cleanroom_D"], size=n_batches) 

api_to_int = {
    "API-101": ["INT-01", "INT-06"], # Atorvastatin (Supplier A & Alternative F)
    "API-102": ["INT-02"],           # Sitagliptin (Supplier B)
    "API-103": ["INT-03"],           # Dapagliflozin (Supplier C)
    "API-104": ["INT-04"],           # Apixaban (Supplier D)
    "API-105": ["INT-05"]            # Duloxetine (Supplier E)
}
intermediates = [np.random.choice(api_to_int[api]) for api in selected_apis] 

df_campaigns = pd.DataFrame({
    "api_batch": [f"BATCH-{20240000 + i}" for i in range(n_batches)],
    "synthesis_end_date": pd.to_datetime(sampled_dates).strftime("%Y-%m-%d"),
    "api_id": selected_apis,
    "cleanroom": cleanrooms,
    "intermediate_id": intermediates,
    "theoretical_kg": np.round(np.random.uniform(50, 250, size=n_batches), 2),
    "solvent_liters_kg": np.round(np.random.normal(18.5, 3.2, size=n_batches), 2),
    "duration_hours": np.round(np.random.normal(36, 6, size=n_batches), 1)
})

df_campaigns = df_campaigns.merge(dim_apis[["api_id", "theoretical_yield_pct"]], on="api_id", how="left")

# Simulate API mass weighed at the end of synthesis (actual_kg)
supplier_penalty = np.where(df_campaigns["intermediate_id"].isin(["INT-04", "INT-06"]), -3.8, 0.0)
realized_yield_ratio = (df_campaigns["theoretical_yield_pct"] + np.random.normal(0, 1.8, size=n_batches) + supplier_penalty) / 100
df_campaigns["actual_kg"] = np.round(df_campaigns["theoretical_kg"] * realized_yield_ratio, 2)

# Calculate actual yield percentage 
df_campaigns["actual_yield_pct"] = np.round((df_campaigns["actual_kg"] / df_campaigns["theoretical_kg"]) * 100, 2)
df_campaigns.drop(columns=["theoretical_yield_pct"], inplace=True)



# 4. Table: Laboratory Information Management System (LIMS)
df_lims = pd.DataFrame({
    "analysis_id": [f"QC-{900000 + i}" for i in range(n_batches)],
    "api_batch": df_campaigns["api_batch"],
    "hplc_purity_pct": np.round(np.random.normal(99.45, 0.32, size=n_batches) + (supplier_penalty * 0.12), 3),
    "kf_moisture_pct": np.round(np.abs(np.random.normal(0.35, 0.18, size=n_batches)), 3),
    "impurity_ppm": np.round(np.abs(np.random.normal(7.5, 4.0, size=n_batches) - (supplier_penalty * 1.5)), 2)
})


# Introduce potential human errors (null values and duplicates) for later cleaning
null_idx = np.random.choice(df_lims.index, size=350, replace=False) # Randomly select 350 distinct row numbers (index) from df_lims
df_lims.loc[null_idx, "kf_moisture_pct"] = np.nan # Overwrite with NA

duplicates = df_lims.sample(n=120, random_state=42)
df_lims = pd.concat([df_lims, duplicates], ignore_index=True) # Append 120 repeated rows directly below the original table

df_campaigns.to_csv("01_data_raw/fact_synthesis_campaigns.csv", index=False)
df_lims.to_csv("01_data_raw/fact_analytical_control_lims.csv", index=False)
