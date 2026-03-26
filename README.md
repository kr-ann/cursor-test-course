# Weekly Steps Report

This project includes a Python script that:
- Loads daily step count data from a CSV file
- Calculates weekly totals and average daily steps
- Exports a weekly summary CSV
- Creates a bar chart of weekly step totals as a PNG

## Files

- `weekly_steps_report.py` - Main script
- `steps.csv` - Sample input data (4 weeks)
- `requirements.txt` - Python dependencies

## Setup

1. (Optional) Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run with default file names:

```bash
python weekly_steps_report.py
```

Or specify custom paths:

```bash
python weekly_steps_report.py --input steps.csv --summary-output weekly_summary.csv --chart-output weekly_steps_totals.png
```

## Output

After running, you will get:
- `weekly_summary.csv` with columns:
  - `week_start`
  - `week_end`
  - `days_recorded`
  - `total_steps`
  - `average_daily_steps`
- `weekly_steps_totals.png` chart image
