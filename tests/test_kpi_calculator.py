import pytest
import pandas as pd
from src.kpi_calculator import KPICalculator


class TestKPICalculator:
    """Test cases for KPICalculator class."""
    
    @pytest.fixture
    def sample_data(self):
        """Create sample data for testing."""
        return pd.DataFrame({
            'order_id': [1, 2, 3, 4],
            'customer_id': [101, 102, 103, 104],
            'product_name': ['Laptop', 'Mouse', 'Keyboard', 'Laptop'],
            'quantity': [1, 2, 1, 2],
            'unit_price': [899.99, 25.50, 75.00, 899.99],
            'order_date': ['2023-01-15', '2023-01-16', '2023-01-17', '2023-01-18']
        })
    
    @pytest.fixture
    def calculator(self, sample_data):
        """Create KPICalculator instance with sample data."""
        return KPICalculator(sample_data)
    
    def test_calculate_total_orders(self, calculator):
        """Test total orders calculation."""
        result = calculator.calculate_total_orders()
        assert result == 4, f"Expected 4 orders, got {result}"
    
    def test_calculate_total_revenue(self, calculator):
        """Test total revenue calculation."""
        result = calculator.calculate_total_revenue()
        expected = (1 * 899.99) + (2 * 25.50) + (1 * 75.00) + (2 * 899.99)
        assert abs(result - expected) < 0.01, f"Expected {expected}, got {result}"
    
    def test_get_top_product(self, calculator):
        """Test top product identification."""
        result = calculator.get_top_product()
        assert result['product_name'] == 'Laptop', f"Expected 'Laptop', got {result['product_name']}"
        assert result['total_quantity'] == 3, f"Expected 3 units, got {result['total_quantity']}"
    
    def test_calculate_all_kpis(self, calculator):
        """Test all KPIs calculation."""
        result = calculator.calculate_all_kpis()
        
        assert 'total_orders' in result
        assert 'total_revenue' in result
        assert 'top_product' in result
        
        assert result['total_orders'] == 4
        assert isinstance(result['total_revenue'], float)
        assert isinstance(result['top_product'], dict)
        assert 'product_name' in result['top_product']
        assert 'total_quantity' in result['top_product']
    
    def test_missing_columns_error(self):
        """Test error handling for missing columns."""
        incomplete_data = pd.DataFrame({
            'order_id': [1, 2],
            'customer_id': [101, 102]
        })
        calculator = KPICalculator(incomplete_data)
        
        with pytest.raises(ValueError, match="Data must contain 'quantity' and 'unit_price' columns"):
            calculator.calculate_total_revenue()
        
        with pytest.raises(ValueError, match="Data must contain 'product_name' and 'quantity' columns"):
            calculator.get_top_product()
    
    def test_empty_data(self):
        """Test handling of empty dataset."""
        empty_data = pd.DataFrame(columns=['order_id', 'customer_id', 'product_name', 'quantity', 'unit_price', 'order_date'])
        calculator = KPICalculator(empty_data)
        
        assert calculator.calculate_total_orders() == 0
        assert calculator.calculate_total_revenue() == 0
