import pandas as pd
from typing import Dict, Any


class KPICalculator:
    """Calculate key performance indicators from order data."""
    
    def __init__(self, data: pd.DataFrame):
        """
        Initialize with cleaned order data.
        
        Args:
            data: Cleaned pandas DataFrame with order information
        """
        self.data = data
    
    def calculate_total_orders(self) -> int:
        """
        Calculate total number of orders.
        
        Returns:
            Total count of orders
        """
        return len(self.data)
    
    def calculate_total_revenue(self) -> float:
        """
        Calculate total revenue from all orders.
        
        Returns:
            Total revenue (quantity * unit_price for all orders)
        """
        if 'quantity' not in self.data.columns or 'unit_price' not in self.data.columns:
            raise ValueError("Data must contain 'quantity' and 'unit_price' columns")
        
        self.data['revenue'] = self.data['quantity'] * self.data['unit_price']
        return self.data['revenue'].sum()
    
    def get_top_product(self) -> Dict[str, Any]:
        """
        Get the top-selling product by quantity.
        
        Returns:
            Dictionary with product name and total quantity sold
        """
        if 'product_name' not in self.data.columns or 'quantity' not in self.data.columns:
            raise ValueError("Data must contain 'product_name' and 'quantity' columns")
        
        product_sales = self.data.groupby('product_name')['quantity'].sum()
        top_product = product_sales.idxmax()
        top_quantity = product_sales.max()
        
        return {
            'product_name': top_product,
            'total_quantity': top_quantity
        }
    
    def calculate_all_kpis(self) -> Dict[str, Any]:
        """
        Calculate all KPIs and return them as a dictionary.
        
        Returns:
            Dictionary containing all calculated KPIs
        """
        return {
            'total_orders': self.calculate_total_orders(),
            'total_revenue': self.calculate_total_revenue(),
            'top_product': self.get_top_product()
        }
