import os
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns

# 1. Load clean data and compute yield deviation vs. target
df_prod = pd.read_csv("02_data_clean/fact_synthesis_campaigns.csv")
df_apis = pd.read_csv("02_data_clean/dim_apis.csv")

df = df_prod.merge(df_apis, on="api_id", how="left")
df["yield_deviation"] = df["actual_yield_pct"] - df["theoretical_yield_pct"]

# 2. Run Spearman rank correlation by API (non-parametric test)
print("Spearman Correlation: Process Parameters vs. Yield Deviation by API")
print("-" * 72)
for api, g in df.groupby("api_name"):
    rho_dur, p_dur = stats.spearmanr(g["duration_hours"], g["yield_deviation"])
    rho_solv, p_solv = stats.spearmanr(g["solvent_liters_kg"], g["yield_deviation"])
    print(f"{api:<22} | Duration: rho={rho_dur:+.3f} (p={p_dur:.3f}) | Solvent: rho={rho_solv:+.3f} (p={p_solv:.3f})")

# 3. Reshape process parameters to long format for side-by-side plotting
os.makedirs("05_statistical_results", exist_ok=True)
sns.set_theme(style="whitegrid", font_scale=1.05)

df_melted = df.melt(
    id_vars=["api_name", "yield_deviation"],
    value_vars=["duration_hours", "solvent_liters_kg"],
    var_name="Process_Parameter",
    value_name="Parameter_Value"
)

df_melted["Process_Parameter"] = df_melted["Process_Parameter"].map({
    "duration_hours": "Synthesis Duration (Hours)",
    "solvent_liters_kg": "Solvent Consumption (Liters / kg API)"
})

# 4. Plot independent linear trends per API to avoid mixing molecule recipes
g = sns.lmplot(
    data=df_melted,
    x="Parameter_Value",
    y="yield_deviation",
    hue="api_name",
    col="Process_Parameter",
    sharex=False,
    height=5.5,
    aspect=1.25,
    palette="Set2",
    scatter_kws={"alpha": 0.12, "s": 10},
    line_kws={"linewidth": 2.2}
)

for ax in g.axes.flat:
    ax.axhline(0, color="#333333", linestyle="--", linewidth=1)
    ax.set_ylabel("Yield Deviation vs. Target (%)", fontweight="bold")
    ax.set_xlabel("")

g.set_titles("{col_name}", fontweight="bold", size=12)
g._legend.set_title("API Molecule")
plt.subplots_adjust(top=0.84)
g.fig.suptitle(
    "Process Parameters vs. Yield Deviation by API (Spearman rho ≈ 0.00 across all APIs)",
    fontweight="bold", fontsize=13
)

for lh in g._legend.legend_handles:
    lh.set_alpha(1)

# 5. Export high-resolution figure for GitHub README
output_path = "05_statistical_results/process_parameters_by_api.png"
plt.savefig(output_path, dpi=300, bbox_inches="tight")
plt.close()

print(f"\nChart saved successfully to: {output_path}")


