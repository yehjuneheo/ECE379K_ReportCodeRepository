import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from urllib.parse import urlparse

df = pd.read_csv("scripts_with_cdn.csv")

df["category"] = df.get("category", "uncategorized").fillna("uncategorized")
df["cdn"] = df.get("cdn", "Unknown").fillna("Unknown").astype(str).str.strip().str.lower()

df["website"] = (
    df["website"]
    .astype(str)
    .str.replace("https://", "", regex=False)
    .str.replace("http://", "", regex=False)
    .str.strip("/")
)

def extract_domain(url):
    try:
        return urlparse(url).netloc
    except:
        return "invalid"

df["domain"] = df["script_url"].apply(extract_domain)


fig1_data = df.groupby("website")["script_url"].count().sort_values(ascending=False)

plt.figure(figsize=(12, 6))
sns.barplot(x=fig1_data.index, y=fig1_data.values, palette="viridis")
plt.xticks(rotation=45, ha="right")
plt.title("External Script Count Per Website")
plt.ylabel("# External Scripts")
plt.xlabel("Website")
plt.tight_layout()
plt.savefig("external_scripts_per_site.png", dpi=300)
plt.close()


fig2_data = df["cdn"].value_counts().head(15)

plt.figure(figsize=(12, 6))
sns.barplot(x=fig2_data.index, y=fig2_data.values, palette="magma")
plt.xticks(rotation=45, ha="right")
plt.title("CDN Provider Frequency Across All Websites")
plt.ylabel("# Scripts Served")
plt.xlabel("CDN Provider")
plt.tight_layout()
plt.savefig("cdn_frequency.png", dpi=300)
plt.close()


scripts_per_cat = df.groupby("category")["script_url"].count()

unique_domains_per_cat = df.groupby("category")["domain"].nunique()

cross_df = pd.DataFrame({
    "Total Scripts": scripts_per_cat,
    "Unique Domains": unique_domains_per_cat
})

# Plot side-by-side grouped bars
plt.figure(figsize=(12, 6))
cross_df.plot(kind="bar", figsize=(12, 6))
plt.title("Cross-Category Comparison\nExternal Scripts & Unique Third-Party Domains")
plt.ylabel("Count")
plt.xlabel("Website Category")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig("cross_category.png", dpi=300)
plt.close()
