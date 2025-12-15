import pandas as pd
import matplotlib.pyplot as plt
import tldextract
from urllib.parse import urlparse

INPUT_CSV = "scripts_with_cdn.csv"
OUTPUT_CSV = "domain_concentration.csv"

def get_registered_domain(url):
    ext = tldextract.extract(url)
    if ext.registered_domain:
        return ext.registered_domain
    return "unknown"


df = pd.read_csv(INPUT_CSV)
df["script_domain"] = df["script_url"].apply(get_registered_domain)

rows = []

for website, site_df in df.groupby("website"):
    total_scripts = len(site_df)
    if total_scripts == 0:
        continue

    domain_counts = site_df["script_domain"].value_counts()

    top1_pct = domain_counts.iloc[:1].sum() / total_scripts * 100
    top3_pct = domain_counts.iloc[:3].sum() / total_scripts * 100
    top5_pct = domain_counts.iloc[:5].sum() / total_scripts * 100

    rows.append({
        "website": website,
        "category": site_df["category"].iloc[0],
        "total_scripts": total_scripts,
        "unique_domains": domain_counts.shape[0],
        "top1_domain_pct": round(top1_pct, 2),
        "top3_domain_pct": round(top3_pct, 2),
        "top5_domain_pct": round(top5_pct, 2),
    })

concentration_df = pd.DataFrame(rows)
concentration_df.to_csv(OUTPUT_CSV, index=False)

print(f"Saved output csv")


# Figure 4.4
plt.figure(figsize=(12, 6))
concentration_df_sorted = concentration_df.sort_values(
    "top1_domain_pct", ascending=False
)

plt.bar(
    concentration_df_sorted["website"],
    concentration_df_sorted["top1_domain_pct"]
)
plt.xticks(rotation=75, ha="right")
plt.ylabel("Percentage of Scripts")
plt.title("Top-1 Third-Party Domain Concentration per Website")
plt.tight_layout()
plt.savefig("top1_concentration.png", dpi=300)
plt.close()


# Figure 4.5
category_avg = (
    concentration_df
    .groupby("category")[["top1_domain_pct", "top3_domain_pct", "top5_domain_pct"]]
    .mean()
    .reset_index()
)

category_avg.plot(
    x="category",
    kind="bar",
    figsize=(10, 6)
)

plt.ylabel("Average Percentage of Scripts")
plt.title("Average Third-Party Domain Concentration by Category")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("category_concentration.png", dpi=300)
plt.close()
