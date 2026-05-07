import pandas as pd
import os
try:
    from .kpi_calculator import KPICalculator
except ImportError:
    from kpi_calculator import KPICalculator


class ETLProcessor:
    """ETL (Extract, Transform, Load) processor for order data."""
    
    def __init__(self, data_path: str):
        """
        Initialize ETL processor with data file path.
        
        Args:
            data_path: Path to the CSV data file
        """
        self.data_path = data_path
        self.raw_data = None
        self.cleaned_data = None
    
    def extract(self) -> pd.DataFrame:
        """
        Extract data from CSV file.
        
        Returns:
            Raw pandas DataFrame from the CSV file
        """
        if not os.path.exists(self.data_path):
            raise FileNotFoundError(f"Data file not found: {self.data_path}")
        
        try:
            self.raw_data = pd.read_csv(self.data_path)
            print(f"✓ Extracted {len(self.raw_data)} rows from {self.data_path}")
            return self.raw_data
        except Exception as e:
            raise Exception(f"Error reading CSV file: {e}")
    
    def transform(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Transform and clean the data.
        
        Args:
            data: Raw DataFrame to clean
            
        Returns:
            Cleaned DataFrame
        """
        # Make a copy to avoid modifying the original
        cleaned = data.copy()
        
        # Check for required columns
        required_columns = ['order_id', 'customer_id', 'product_name', 'quantity', 'unit_price', 'order_date']
        missing_columns = [col for col in required_columns if col not in cleaned.columns]
        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")
        
        # Remove duplicate rows
        before_dedup = len(cleaned)
        cleaned = cleaned.drop_duplicates()
        after_dedup = len(cleaned)
        if before_dedup != after_dedup:
            print(f"✓ Removed {before_dedup - after_dedup} duplicate rows")
        
        # Handle missing values
        before_fill = len(cleaned)
        cleaned = cleaned.dropna(subset=['order_id', 'customer_id', 'product_name', 'quantity', 'unit_price'])
        after_fill = len(cleaned)
        if before_fill != after_fill:
            print(f"✓ Removed {before_fill - after_fill} rows with missing critical values")
        
        # Convert data types (now that we've removed NaN values)
        cleaned['order_id'] = cleaned['order_id'].astype(int)
        cleaned['customer_id'] = cleaned['customer_id'].astype(int)
        cleaned['quantity'] = cleaned['quantity'].astype(int)
        cleaned['unit_price'] = cleaned['unit_price'].astype(float)
        cleaned['order_date'] = pd.to_datetime(cleaned['order_date'], errors='coerce')
        
        # Remove rows with invalid dates
        invalid_dates = cleaned['order_date'].isna().sum()
        if invalid_dates > 0:
            cleaned = cleaned.dropna(subset=['order_date'])
            print(f"✓ Removed {invalid_dates} rows with invalid dates")
        
        # Remove rows with negative quantities or prices
        invalid_values = ((cleaned['quantity'] <= 0) | (cleaned['unit_price'] <= 0)).sum()
        if invalid_values > 0:
            cleaned = cleaned[(cleaned['quantity'] > 0) & (cleaned['unit_price'] > 0)]
            print(f"✓ Removed {invalid_values} rows with invalid quantities or prices")
        
        self.cleaned_data = cleaned
        print(f"✓ Transformed data: {len(cleaned)} clean rows remaining")
        return cleaned
    
    def load(self, data: pd.DataFrame) -> None:
        """
        Load phase - calculate and display KPIs.
        
        Args:
            data: Cleaned DataFrame for KPI calculation
        """
        calculator = KPICalculator(data)
        kpis = calculator.calculate_all_kpis()
        
        print("\n" + "="*50)
        print("KEY PERFORMANCE INDICATORS (KPIs)")
        print("="*50)
        print(f"📊 Total Orders: {kpis['total_orders']:,}")
        print(f"💰 Total Revenue: ${kpis['total_revenue']:,.2f}")
        print(f"🏆 Top Product: {kpis['top_product']['product_name']} "
              f"({kpis['top_product']['total_quantity']} units sold)")
        print("="*50)
    
    def run_etl(self) -> None:
        """
        Run the complete ETL process.
        """
        print("🚀 Starting ETL Process...")
        print("-" * 30)
        
        # Extract
        raw_data = self.extract()
        
        # Transform
        cleaned_data = self.transform(raw_data)
        
        # Load (KPI calculation)
        self.load(cleaned_data)
        
        print("\n✅ ETL Process completed successfully!")


def main():
    """Main function to run the ETL process."""
    # Get the data file path
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(current_dir, '..', 'data', 'orders.csv')
    
    # Run ETL process
    etl = ETLProcessor(data_path)
    etl.run_etl()


if __name__ == "__main__":
    main()
