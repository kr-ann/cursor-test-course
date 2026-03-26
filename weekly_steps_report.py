#!/usr/bin/env python3
"""Generate weekly step summaries and a weekly totals chart from CSV data."""

from __future__ import annotations

import argparse
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path(".mplconfig").resolve()))

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Load daily step data from a CSV file, calculate weekly totals and "
            "average daily steps, export a weekly summary CSV, and create a PNG chart."
        )
    )
    parser.add_argument(
        "--input",
        default="steps.csv",
        help="Path to input CSV with columns: date, steps (default: steps.csv)",
    )
    parser.add_argument(
        "--summary-output",
        default="weekly_summary.csv",
        help="Path for generated weekly summary CSV (default: weekly_summary.csv)",
    )
    parser.add_argument(
        "--chart-output",
        default="weekly_steps_totals.png",
        help="Path for generated PNG chart (default: weekly_steps_totals.png)",
    )
    return parser.parse_args()


def build_weekly_summary(df: pd.DataFrame) -> pd.DataFrame:
    required_columns = {"date", "steps"}
    missing_columns = required_columns - set(df.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Missing required column(s): {missing}")

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["steps"] = pd.to_numeric(df["steps"], errors="coerce")

    invalid_rows = df["date"].isna() | df["steps"].isna()
    if invalid_rows.any():
        raise ValueError(
            "Input CSV contains invalid date or step values. "
            "Please fix malformed rows and try again."
        )

    # Align each date to the Monday of its week.
    df["week_start"] = df["date"] - pd.to_timedelta(df["date"].dt.weekday, unit="D")

    weekly = (
        df.groupby("week_start", as_index=False)
        .agg(
            total_steps=("steps", "sum"),
            average_daily_steps=("steps", "mean"),
            days_recorded=("steps", "count"),
        )
        .sort_values("week_start")
    )
    weekly["week_end"] = weekly["week_start"] + pd.to_timedelta(6, unit="D")

    weekly["total_steps"] = weekly["total_steps"].round(0).astype(int)
    weekly["average_daily_steps"] = weekly["average_daily_steps"].round(2)

    weekly["week_start"] = weekly["week_start"].dt.date
    weekly["week_end"] = weekly["week_end"].dt.date
    return weekly[
        ["week_start", "week_end", "days_recorded", "total_steps", "average_daily_steps"]
    ]


def create_chart(weekly: pd.DataFrame, chart_output: Path) -> None:
    labels = [str(value) for value in weekly["week_start"]]
    totals = weekly["total_steps"].tolist()

    plt.figure(figsize=(10, 6))
    bars = plt.bar(labels, totals)
    plt.title("Weekly Step Totals")
    plt.xlabel("Week Starting")
    plt.ylabel("Total Steps")
    plt.xticks(rotation=30, ha="right")

    for bar, total in zip(bars, totals):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{total}",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    plt.tight_layout()
    plt.savefig(chart_output, dpi=150)
    plt.close()


def main() -> None:
    args = parse_args()
    input_path = Path(args.input)
    summary_output = Path(args.summary_output)
    chart_output = Path(args.chart_output)

    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    df = pd.read_csv(input_path)
    weekly = build_weekly_summary(df)

    weekly.to_csv(summary_output, index=False)
    create_chart(weekly, chart_output)

    print(f"Loaded input: {input_path}")
    print(f"Wrote weekly summary: {summary_output}")
    print(f"Saved weekly chart: {chart_output}")


if __name__ == "__main__":
    main()
