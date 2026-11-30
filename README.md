# Pharma-Chemical-API-Analytics
End-to-end chemical and pharma analytics (Python, SQL, Power BI) on 15,000 simulated API synthesis batches and LIMS quality data to isolate OOS causes.

## Dependencies
pandas==3.1.1
numpy==2.5.5
scipy==1.18.1
seaborn==0.13.2
matplotlib==3.11.2

## Project Workflow

**1. Data Generation & Cleaning (Python):** Built a synthetic pharma dataset of 15,000 API batches with data issues (missing values and duplicate LIMS records). Also introduced yield, purity, and impurity penalties for batches using intermediates INT-04 and INT-06 (Suppliers D and F), then cleaned the data for analysis.

**2. SQL Validation:** Ran SQL queries to confirm that batches using INT-04 and INT-06 drive the highest OOS rejection rates and yield drops. Used these results to validate the core metrics in Power BI.

**3. Power BI Dashboard:** Evaluated business impact (rejected batches, financial loss in EUR, and yield deviation) overall and by API, year, and supplier. Page 2 drills down into OOS root causes across HPLC purity and impurity limits, as well as cleanroom performance.

**4. Statistical Analysis (Python):** Applied Spearman correlation tests per API to check if yield drops were tied to solvent consumption or synthesis duration, ruling out internal plant parameters and pointing to supplier quality.


## Power BI Dashboard & Statistical Findings

### 1. API Manufacturing & Quality Control (Page 1)
![Power BI Executive Overview](<06_PowerBI/API Manufacturing and Quality Control.png>)

### 2. Batch Rejection Cause (Page 2)
![Power BI OOS Root Cause](<06_PowerBI/Batch Rejection Cause.png>)

### 3. Statistical Process Analysis (Python)
![Process Parameters by API](05_statistical_results/process_parameters_by_api.png)


## **Conclusions**

• **Supplier Impact (INT-04 and INT-06):** APIs produced with intermediates 04 and 06 (Suppliers D and F) show a sharp drop in yield and very high rejection rates, driven by both failing HPLC purity and high impurity levels.

• **The Supplier B Anomaly:** Supplier B (Sitagliptin) maintains optimal yield, yet shows a 41.85% rejection rate. Looking at the lab metrics, this points to issues during purification steps (failing to remove impurities enough to meet its strict specification limits) rather than raw material yield loss.

• **Internal Process Ruled Out:** Cleanroom assignment shows no impact on batch performance. Additionally, Spearman correlation tests confirm that yield drops are unrelated to synthesis duration or solvent consumption.


*Note: This is an initial exploratory analysis. Future iterations could include formal hypothesis testing across suppliers and cleanrooms (e.g., Mann-Whitney U / Kruskal-Wallis) or multivariate modeling.*

