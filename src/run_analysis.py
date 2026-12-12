"""
Step 3: Run every SQL query in sql/, save the results as CSV tables
and draw a chart for the most important ones.

Outputs: outputs/tables/*.csv and outputs/charts/*.png
"""

import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # draw charts to files, no window needed
import matplotlib.pyplot as plt
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "olist.db"
SQL_DIR = PROJECT_DIR / "sql"
TABLE_DIR = PROJECT_DIR / "outputs" / "tables"
CHART_DIR = PROJECT_DIR / "outputs" / "charts"

MAIN_COLOR = "#2E6FBA"
ALERT_COLOR = "#D9534F"


def run_query(conn, file_name):
    """Read a .sql file, run it and return the result as a DataFrame."""
    query = (SQL_DIR / file_name).read_text(encoding="utf-8")
    return pd.read_sql(query, conn)


def style_axes(ax, title, xlabel="", ylabel=""):
    ax.set_title(title, fontsize=13, fontweight="bold", loc="left")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.3)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(CHART_DIR / name, dpi=150)
    plt.close(fig)


def chart_monthly_sales(df):
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(df["month"], df["revenue"] / 1000, marker="o", color=MAIN_COLOR)
    style_axes(ax, "Monthly revenue (delivered orders)", ylabel="Revenue (thousand BRL)")
    ax.tick_params(axis="x", rotation=45)

    # Highlight the Black Friday peak.
    peak = df.loc[df["revenue"].idxmax()]
    ax.annotate("Black Friday\n(Nov 2017)",
                xy=(peak["month"], peak["revenue"] / 1000),
                xytext=(-110, -10), textcoords="offset points",
                arrowprops=dict(arrowstyle="->", color="gray"))
    save(fig, "01_monthly_revenue.png")


def chart_top_categories(df):
    df = df.sort_values("revenue")
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(df["category"], df["revenue"] / 1000, color=MAIN_COLOR)
    style_axes(ax, "Top 10 categories by revenue", xlabel="Revenue (thousand BRL)")
    ax.grid(axis="y", alpha=0)
    ax.grid(axis="x", alpha=0.3)
    save(fig, "02_top_categories.png")


def chart_states(df):
    fig, ax1 = plt.subplots(figsize=(11, 5))
    ax1.bar(df["state"], df["orders"], color=MAIN_COLOR, label="Orders")
    style_axes(ax1, "Orders and average delivery time by state", ylabel="Orders")

    ax2 = ax1.twinx()
    ax2.plot(df["state"], df["avg_delivery_days"], color=ALERT_COLOR,
             marker="o", label="Avg delivery days")
    ax2.set_ylabel("Average delivery days")
    ax2.spines[["top"]].set_visible(False)

    # One legend for both axes, placed above the plot so it does not hide data.
    handles = ax1.get_legend_handles_labels()[0] + ax2.get_legend_handles_labels()[0]
    ax1.legend(handles=handles, loc="lower right", bbox_to_anchor=(1, 1.0),
               ncol=2, frameon=False)
    save(fig, "03_states.png")


def chart_delivery_vs_review(df):
    labels = df["delivery_bucket"].str[3:]  # remove the "1) " ordering prefix
    colors = [ALERT_COLOR if v < 4 else MAIN_COLOR for v in df["avg_review_score"]]

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(labels, df["avg_review_score"], color=colors)
    ax.bar_label(bars, fmt="%.2f", padding=3)
    ax.set_ylim(0, 5)
    style_axes(ax, "Longer delivery = lower review score",
               xlabel="Delivery time", ylabel="Average review score (1-5)")
    save(fig, "04_delivery_vs_review.png")


def chart_late_delivery(df):
    df = df.set_index("delivery_status").loc[["On time", "Late"]]
    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.bar(df.index, df["low_score_pct"], color=[MAIN_COLOR, ALERT_COLOR])
    ax.bar_label(bars, fmt="%.1f%%", padding=3)
    style_axes(ax, "Share of 1-2 star reviews", ylabel="% of orders")
    save(fig, "05_late_delivery.png")


def main():
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    CHART_DIR.mkdir(parents=True, exist_ok=True)

    charts = {
        "01_monthly_sales.sql": chart_monthly_sales,
        "02_top_categories.sql": chart_top_categories,
        "03_sales_by_state.sql": chart_states,
        "04_delivery_time_vs_review.sql": chart_delivery_vs_review,
        "05_late_delivery_impact.sql": chart_late_delivery,
    }

    with sqlite3.connect(DB_PATH) as conn:
        for sql_file in sorted(SQL_DIR.glob("*.sql")):
            df = run_query(conn, sql_file.name)
            df.to_csv(TABLE_DIR / f"{sql_file.stem}.csv", index=False)

            print(f"\n=== {sql_file.stem} ===")
            print(df.head(10).to_string(index=False))

            if sql_file.name in charts:
                charts[sql_file.name](df)

    print(f"\nTables saved to {TABLE_DIR}")
    print(f"Charts saved to {CHART_DIR}")


if __name__ == "__main__":
    main()
