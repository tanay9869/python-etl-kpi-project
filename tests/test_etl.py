import pytest
import pandas as pd
import os
import tempfile
from src.etl import ETLProcessor


class TestETLProcessor:
    """Test cases for ETLProcessor class."""
    
    @pytest.fixture
    def sample_csv(self):
        """Create a temporary CSV file with sample data."""
        sample_data = """order_id,customer_id,product_name,quantity,unit_price,order_date
1,101,Laptop,1,899.99,2023-01-15
2,102,Mouse,2,25.50,2023-01-16
3,103,Keyboard,1,75.00,2023-01-17
4,101,Laptop,2,899.99,2023-01-18
5,104,Mouse,1,25.50,2023-01-19
"""
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write(sample_data)
            temp_path = f.name
        
        yield temp_path
        
        # Clean up
        os.unlink(temp_path)
    
    @pytest.fixture
    def dirty_csv(self):
        """Create a temporary CSV file with dirty data."""
        dirty_data = """order_id,customer_id,product_name,quantity,unit_price,order_date
1,101,Laptop,1,899.99,2023-01-15
2,102,Mouse,2,25.50,2023-01-16
3,,Keyboard,1,75.00,2023-01-17
4,101,Laptop,-1,899.99,2023-01-18
5,104,Mouse,1,0,2023-01-19
6,105,Monitor,2,299.99,invalid-date
1,101,Laptop,1,899.99,2023-01-15
"""
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write(dirty_data)
            temp_path = f.name
        
        yield temp_path
        
        # Clean up
        os.unlink(temp_path)
    
    def test_extract_success(self, sample_csv):
        """Test successful data extraction."""
        etl = ETLProcessor(sample_csv)
        data = etl.extract()
        
        assert isinstance(data, pd.DataFrame)
        assert len(data) == 5
        assert list(data.columns) == ['order_id', 'customer_id', 'product_name', 'quantity', 'unit_price', 'order_date']
    
    def test_extract_file_not_found(self):
        """Test extraction with non-existent file."""
        etl = ETLProcessor('non_existent_file.csv')
        
        with pytest.raises(FileNotFoundError, match="Data file not found"):
            etl.extract()
    
    def test_transform_clean_data(self, sample_csv):
        """Test transformation with clean data."""
        etl = ETLProcessor(sample_csv)
        raw_data = etl.extract()
        cleaned_data = etl.transform(raw_data)
        
        assert isinstance(cleaned_data, pd.DataFrame)
        assert len(cleaned_data) == 5  # All rows should remain
        
        # Check data types
        assert cleaned_data['order_id'].dtype == 'int64'
        assert cleaned_data['customer_id'].dtype == 'int64'
        assert cleaned_data['quantity'].dtype == 'int64'
        assert cleaned_data['unit_price'].dtype == 'float64'
        assert pd.api.types.is_datetime64_any_dtype(cleaned_data['order_date'])
    
    def test_transform_dirty_data(self, dirty_csv):
        """Test transformation with dirty data."""
        etl = ETLProcessor(dirty_csv)
        raw_data = etl.extract()
        cleaned_data = etl.transform(raw_data)
        
        # Should remove rows with missing customer_id, negative quantity, zero price, invalid date, and duplicates
        assert len(cleaned_data) == 3  # Only clean rows remain
        
        # Verify all remaining rows have valid data
        assert all(cleaned_data['quantity'] > 0)
        assert all(cleaned_data['unit_price'] > 0)
        assert all(cleaned_data['order_date'].notna())
        assert len(cleaned_data) == len(cleaned_data.drop_duplicates())
    
    def test_transform_missing_columns(self):
        """Test transformation with missing required columns."""
        incomplete_data = pd.DataFrame({
            'order_id': [1, 2],
            'customer_id': [101, 102]
        })
        
        etl = ETLProcessor('dummy_path.csv')
        
        with pytest.raises(ValueError, match="Missing required columns"):
            etl.transform(incomplete_data)
    
    def test_run_etl_complete_process(self, sample_csv):
        """Test the complete ETL process."""
        etl = ETLProcessor(sample_csv)
        
        # This should run without errors
        etl.run_etl()
        
        # Verify that data was processed
        assert etl.raw_data is not None
        assert etl.cleaned_data is not None
        assert len(etl.cleaned_data) == 5
    
    def test_data_cleaning_statistics(self, dirty_csv):
        """Test that data cleaning statistics are reported correctly."""
        etl = ETLProcessor(dirty_csv)
        raw_data = etl.extract()
        
        # Capture print output (this is a basic test - in real scenarios you might use capsys)
        cleaned_data = etl.transform(raw_data)
        
        # Verify cleaning occurred
        assert len(cleaned_data) < len(raw_data)
        assert etl.cleaned_data is not None
