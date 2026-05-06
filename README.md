# Python ETL + KPI Mini Project

A beginner-friendly Python project that demonstrates ETL (Extract, Transform, Load) processes with KPI calculations.

## Project Structure

```
python-etl-kpi-project/
├── README.md
├── requirements.txt
├── data/
│   └── orders.csv
├── src/
│   ├── __init__.py
│   ├── etl.py
│   └── kpi_calculator.py
└── tests/
    ├── __init__.py
    ├── test_etl.py
    └── test_kpi_calculator.py
```

## Setup Instructions

1. **Create virtual environment:**
   ```bash
   python -m venv .venv
   ```

2. **Activate virtual environment:**
   - Windows: `.venv\Scripts\activate`
   - Mac/Linux: `source .venv/bin/activate`

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the ETL script:**
   ```bash
   python src/etl.py
   ```

5. **Run tests:**
   ```bash
   pytest -q
   ```

## What This Project Does

- **Extract:** Reads synthetic order data from a CSV file
- **Transform:** Cleans and processes the data (handles missing values, validates data types)
- **Load:** Calculates and displays key performance indicators (KPIs)
- **KPIs Calculated:**
  - Total number of orders
  - Total revenue
  - Top-selling product by quantity

## Key Features

- Synthetic data generation (no real customer data)
- Data cleaning and validation
- Modular code structure
- Unit tests with pytest
- No secrets or API keys required

## Dependencies

- pandas: Data manipulation and analysis
- pytest: Testing framework

## Running the Project

After setup, simply run:
```bash
python src/etl.py
```

This will:
1. Load the synthetic order data
2. Clean and process the data
3. Calculate and display the three KPIs

## Testing

Run all tests with:
```bash
pytest -q
```

This will execute unit tests for both the ETL process and KPI calculations.
