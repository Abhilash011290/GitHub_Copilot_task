"""
Comprehensive Test Suite for Sales Analytics REST API
Tests both inefficient and optimized implementations
"""

import pytest
import json
from datetime import datetime, timedelta
from unittest.mock import patch
from sales_api import app, SalesAPIOptimized, SalesAPIInefficient
import sales_api


class TestSalesAPIOptimized:
    """Test suite for optimized implementation"""
    
    @pytest.fixture(autouse=True)
    def reset_api(self):
        """Reset API state before each test"""
        sales_api.sales_api = SalesAPIOptimized()
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        app.config['TESTING'] = True
        with app.test_client() as client:
            yield client
    
    @pytest.fixture
    def sample_transactions(self):
        """Sample transaction data"""
        return [
            {'product': 'Laptop', 'customer': 'John', 'amount': 1200, 'date': '2026-01-15'},
            {'product': 'Mouse', 'customer': 'John', 'amount': 50, 'date': '2026-01-16'},
            {'product': 'Laptop', 'customer': 'Jane', 'amount': 1200, 'date': '2026-01-17'},
            {'product': 'Keyboard', 'customer': 'Bob', 'amount': 150, 'date': '2026-01-18'},
            {'product': 'Monitor', 'customer': 'Alice', 'amount': 400, 'date': '2026-01-19'},
        ]
    
    # =========================================================================
    # CRUD OPERATION TESTS
    # =========================================================================
    
    def test_create_transaction_success(self, client):
        """Test successful transaction creation"""
        transaction = {
            'product': 'Laptop',
            'customer': 'John',
            'amount': 1200,
            'date': '2026-01-15'
        }
        response = client.post('/transactions', json=transaction)
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['id'] == 1
        assert data['product'] == 'Laptop'
        assert data['customer'] == 'John'
        assert data['amount'] == 1200
        assert data['date'] == '2026-01-15'
    
    def test_create_transaction_missing_fields(self, client):
        """Test transaction creation with missing fields"""
        transaction = {
            'product': 'Laptop',
            'customer': 'John'
            # Missing 'amount' and 'date'
        }
        response = client.post('/transactions', json=transaction)
        
        assert response.status_code == 400
        assert 'error' in response.get_json()
    
    def test_create_multiple_transactions(self, client, sample_transactions):
        """Test creating multiple transactions"""
        for i, txn in enumerate(sample_transactions):
            response = client.post('/transactions', json=txn)
            assert response.status_code == 201
            assert response.get_json()['id'] == i + 1
    
    def test_get_transaction_success(self, client, sample_transactions):
        """Test retrieving a specific transaction"""
        # Create a transaction first
        client.post('/transactions', json=sample_transactions[0])
        
        # Get it back
        response = client.get('/transactions/1')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['id'] == 1
        assert data['product'] == 'Laptop'
        assert data['customer'] == 'John'
    
    def test_get_transaction_not_found(self, client):
        """Test retrieving non-existent transaction"""
        response = client.get('/transactions/999')
        
        assert response.status_code == 404
        assert 'error' in response.get_json()
        assert 'not found' in response.get_json()['error'].lower()
    
    def test_get_all_transactions(self, client, sample_transactions):
        """Test retrieving all transactions"""
        # Create multiple transactions
        for txn in sample_transactions:
            client.post('/transactions', json=txn)
        
        response = client.get('/transactions')
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == len(sample_transactions)
    
    def test_update_transaction_success(self, client, sample_transactions):
        """Test updating a transaction"""
        # Create a transaction
        client.post('/transactions', json=sample_transactions[0])
        
        # Update it
        update_data = {'amount': 1500, 'customer': 'John Smith'}
        response = client.put('/transactions/1', json=update_data)
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['amount'] == 1500
        assert data['customer'] == 'John Smith'
        assert data['product'] == 'Laptop'  # Unchanged
    
    def test_update_transaction_not_found(self, client):
        """Test updating non-existent transaction"""
        response = client.put('/transactions/999', json={'amount': 500})
        
        assert response.status_code == 404
        assert 'error' in response.get_json()
    
    def test_delete_transaction_success(self, client, sample_transactions):
        """Test deleting a transaction"""
        # Create a transaction
        client.post('/transactions', json=sample_transactions[0])
        
        # Delete it
        response = client.delete('/transactions/1')
        
        assert response.status_code == 200
        assert 'deleted' in response.get_json()['message'].lower()
        
        # Verify it's gone
        response = client.get('/transactions/1')
        assert response.status_code == 404
    
    def test_delete_transaction_not_found(self, client):
        """Test deleting non-existent transaction"""
        response = client.delete('/transactions/999')
        
        assert response.status_code == 404
        assert 'error' in response.get_json()
    
    # =========================================================================
    # ANALYTICS ENDPOINT TESTS
    # =========================================================================
    
    def test_sales_by_product_empty(self, client):
        """Test sales by product with no transactions"""
        response = client.get('/analytics/sales-by-product')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data == {}
    
    def test_sales_by_product_single(self, client, sample_transactions):
        """Test sales by product with single product"""
        client.post('/transactions', json=sample_transactions[0])
        
        response = client.get('/analytics/sales-by-product')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['Laptop'] == 1200
    
    def test_sales_by_product_multiple(self, client, sample_transactions):
        """Test sales by product with multiple products"""
        for txn in sample_transactions:
            client.post('/transactions', json=txn)
        
        response = client.get('/analytics/sales-by-product')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['Laptop'] == 2400  # 1200 + 1200
        assert data['Mouse'] == 50
        assert data['Keyboard'] == 150
        assert data['Monitor'] == 400
    
    def test_sales_by_product_after_update(self, client, sample_transactions):
        """Test sales by product updates after transaction update"""
        client.post('/transactions', json=sample_transactions[0])
        
        # Update the transaction amount
        client.put('/transactions/1', json={'amount': 1500})
        
        response = client.get('/analytics/sales-by-product')
        data = response.get_json()
        assert data['Laptop'] == 1500
    
    def test_sales_by_product_after_delete(self, client, sample_transactions):
        """Test sales by product updates after deletion"""
        for txn in sample_transactions[:2]:
            client.post('/transactions', json=txn)
        
        # Delete first transaction
        client.delete('/transactions/1')
        
        response = client.get('/analytics/sales-by-product')
        data = response.get_json()
        # Laptop total becomes 0 after deletion (still in dict)
        assert data['Laptop'] == 0
        assert data['Mouse'] == 50
    
    def test_top_customers_empty(self, client):
        """Test top customers with no transactions"""
        response = client.get('/analytics/top-customers')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data == []
    
    def test_top_customers_single(self, client, sample_transactions):
        """Test top customers with single customer"""
        client.post('/transactions', json=sample_transactions[0])
        
        response = client.get('/analytics/top-customers')
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
        assert data[0]['customer'] == 'John'
        assert data[0]['total'] == 1200
    
    def test_top_customers_multiple(self, client, sample_transactions):
        """Test top customers with multiple customers"""
        for txn in sample_transactions:
            client.post('/transactions', json=txn)
        
        response = client.get('/analytics/top-customers')
        
        assert response.status_code == 200
        data = response.get_json()
        
        # John: 1200 + 50 = 1250
        assert data[0]['customer'] == 'John'
        assert data[0]['total'] == 1250
        
        # Jane: 1200
        assert data[1]['customer'] == 'Jane'
        assert data[1]['total'] == 1200
        
        # Alice: 400
        assert data[2]['customer'] == 'Alice'
        assert data[2]['total'] == 400
        
        # Bob: 150
        assert data[3]['customer'] == 'Bob'
        assert data[3]['total'] == 150
    
    def test_top_customers_limit(self, client, sample_transactions):
        """Test top customers with limit parameter"""
        for txn in sample_transactions:
            client.post('/transactions', json=txn)
        
        response = client.get('/analytics/top-customers?limit=2')
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 2
        assert data[0]['customer'] == 'John'
        assert data[1]['customer'] == 'Jane'
    
    def test_top_customers_limit_exceeded(self, client, sample_transactions):
        """Test top customers with limit exceeding available customers"""
        for txn in sample_transactions[:2]:
            client.post('/transactions', json=txn)
        
        response = client.get('/analytics/top-customers?limit=100')
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1  # Only John in both transactions
    
    # =========================================================================
    # FILTERING TESTS
    # =========================================================================
    
    def test_filter_by_product(self, client, sample_transactions):
        """Test filtering transactions by product"""
        for txn in sample_transactions:
            client.post('/transactions', json=txn)
        
        response = client.get('/transactions?product=Laptop')
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 2
        assert all(txn['product'] == 'Laptop' for txn in data)
    
    def test_filter_by_customer(self, client, sample_transactions):
        """Test filtering transactions by customer"""
        for txn in sample_transactions:
            client.post('/transactions', json=txn)
        
        response = client.get('/transactions?customer=John')
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 2
        assert all(txn['customer'] == 'John' for txn in data)
    
    def test_filter_by_product_and_customer(self, client, sample_transactions):
        """Test filtering by both product and customer"""
        for txn in sample_transactions:
            client.post('/transactions', json=txn)
        
        response = client.get('/transactions?product=Laptop&customer=John')
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
        assert data[0]['product'] == 'Laptop'
        assert data[0]['customer'] == 'John'
    
    def test_filter_by_date_range(self, client, sample_transactions):
        """Test filtering by date range"""
        for txn in sample_transactions:
            client.post('/transactions', json=txn)
        
        response = client.get('/transactions?start_date=2026-01-16&end_date=2026-01-18')
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 3  # Jan 16, 17, 18
    
    def test_filter_by_start_date_only(self, client, sample_transactions):
        """Test filtering by start date only"""
        for txn in sample_transactions:
            client.post('/transactions', json=txn)
        
        response = client.get('/transactions?start_date=2026-01-17')
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 3  # Jan 17, 18, 19
    
    def test_filter_by_end_date_only(self, client, sample_transactions):
        """Test filtering by end date only"""
        for txn in sample_transactions:
            client.post('/transactions', json=txn)
        
        response = client.get('/transactions?end_date=2026-01-17')
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 3  # Jan 15, 16, 17
    
    def test_filter_no_results(self, client, sample_transactions):
        """Test filtering with no matching results"""
        for txn in sample_transactions:
            client.post('/transactions', json=txn)
        
        response = client.get('/transactions?product=NonExistent')
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 0
    
    def test_filter_multiple_conditions(self, client, sample_transactions):
        """Test filtering with multiple conditions"""
        for txn in sample_transactions:
            client.post('/transactions', json=txn)
        
        response = client.get('/transactions?product=Laptop&customer=Jane&start_date=2026-01-17&end_date=2026-01-17')
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
        assert data[0]['product'] == 'Laptop'
        assert data[0]['customer'] == 'Jane'
        assert data[0]['date'] == '2026-01-17'
    
    # =========================================================================
    # HEALTH CHECK TEST
    # =========================================================================
    
    def test_health_endpoint(self, client):
        """Test health check endpoint"""
        response = client.get('/health')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'healthy'
    
    # =========================================================================
    # DATA CONSISTENCY TESTS
    # =========================================================================
    
    def test_sequential_operations(self, client, sample_transactions):
        """Test data consistency through sequential operations"""
        # Create
        client.post('/transactions', json=sample_transactions[0])
        
        # Verify
        response = client.get('/transactions/1')
        assert response.get_json()['amount'] == 1200
        
        # Update
        client.put('/transactions/1', json={'amount': 1500})
        
        # Verify update
        response = client.get('/transactions/1')
        assert response.get_json()['amount'] == 1500
        
        # Check in analytics
        response = client.get('/analytics/sales-by-product')
        assert response.get_json()['Laptop'] == 1500
        
        # Delete
        client.delete('/transactions/1')
        
        # Verify deletion
        response = client.get('/transactions/1')
        assert response.status_code == 404
        
        # Check analytics after delete (Laptop total becomes 0)
        response = client.get('/analytics/sales-by-product')
        assert response.get_json().get('Laptop', 0) == 0
    
    def test_concurrent_product_totals(self, client):
        """Test that product totals stay consistent"""
        transactions = [
            {'product': 'Laptop', 'customer': 'C1', 'amount': 100, 'date': '2026-01-15'},
            {'product': 'Laptop', 'customer': 'C2', 'amount': 200, 'date': '2026-01-16'},
            {'product': 'Laptop', 'customer': 'C3', 'amount': 300, 'date': '2026-01-17'},
        ]
        
        for txn in transactions:
            client.post('/transactions', json=txn)
        
        response = client.get('/analytics/sales-by-product')
        assert response.get_json()['Laptop'] == 600
    
    def test_customer_totals_consistency(self, client):
        """Test that customer totals stay consistent"""
        transactions = [
            {'product': 'P1', 'customer': 'John', 'amount': 100, 'date': '2026-01-15'},
            {'product': 'P2', 'customer': 'John', 'amount': 200, 'date': '2026-01-16'},
            {'product': 'P3', 'customer': 'John', 'amount': 300, 'date': '2026-01-17'},
        ]
        
        for txn in transactions:
            client.post('/transactions', json=txn)
        
        response = client.get('/analytics/top-customers?limit=1')
        data = response.get_json()
        assert data[0]['customer'] == 'John'
        assert data[0]['total'] == 600


class TestSalesAPIInefficient:
    """Quick tests for inefficient implementation to verify it also works"""
    
    def test_inefficient_create_and_retrieve(self):
        """Test inefficient implementation"""
        api = SalesAPIInefficient()
        
        transaction = {
            'product': 'Laptop',
            'customer': 'John',
            'amount': 1200,
            'date': '2026-01-15'
        }
        
        created = api.create_transaction(transaction)
        assert created['id'] == 1
        
        retrieved = api.get_transaction(1)
        assert retrieved == created
    
    def test_inefficient_analytics(self):
        """Test inefficient analytics work"""
        api = SalesAPIInefficient()
        
        transactions = [
            {'product': 'Laptop', 'customer': 'John', 'amount': 1200, 'date': '2026-01-15'},
            {'product': 'Mouse', 'customer': 'Jane', 'amount': 50, 'date': '2026-01-16'},
        ]
        
        for txn in transactions:
            api.create_transaction(txn)
        
        sales = api.total_sales_per_product()
        assert sales['Laptop'] == 1200
        assert sales['Mouse'] == 50


class TestEdgeCases:
    """Test edge cases and error handling"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        app.config['TESTING'] = True
        with app.test_client() as client:
            yield client
    
    def test_zero_amount_transaction(self, client):
        """Test transaction with zero amount"""
        transaction = {
            'product': 'Free Item',
            'customer': 'John',
            'amount': 0,
            'date': '2026-01-15'
        }
        response = client.post('/transactions', json=transaction)
        
        assert response.status_code == 201
        assert response.get_json()['amount'] == 0
    
    def test_negative_amount_transaction(self, client):
        """Test transaction with negative amount (refund)"""
        transaction = {
            'product': 'Laptop',
            'customer': 'John',
            'amount': -500,
            'date': '2026-01-15'
        }
        response = client.post('/transactions', json=transaction)
        
        assert response.status_code == 201
        assert response.get_json()['amount'] == -500
    
    def test_large_amount_transaction(self, client):
        """Test transaction with large amount"""
        transaction = {
            'product': 'Diamond',
            'customer': 'Rich Person',
            'amount': 999999.99,
            'date': '2026-01-15'
        }
        response = client.post('/transactions', json=transaction)
        
        assert response.status_code == 201
        assert response.get_json()['amount'] == 999999.99
    
    def test_special_characters_in_product(self, client):
        """Test product name with special characters"""
        transaction = {
            'product': 'Laptop (15") - Premium Edition',
            'customer': 'John',
            'amount': 1200,
            'date': '2026-01-15'
        }
        response = client.post('/transactions', json=transaction)
        
        assert response.status_code == 201
        assert response.get_json()['product'] == 'Laptop (15") - Premium Edition'
    
    def test_unicode_in_customer_name(self, client):
        """Test customer name with unicode characters"""
        transaction = {
            'product': 'Laptop',
            'customer': 'João Silva',
            'amount': 1200,
            'date': '2026-01-15'
        }
        response = client.post('/transactions', json=transaction)
        
        assert response.status_code == 201
        assert response.get_json()['customer'] == 'João Silva'


# ============================================================================
# Test Execution
# ============================================================================

if __name__ == '__main__':
    # Run with pytest
    # Command: pytest test_sales_api.py -v
    # Or:      pytest test_sales_api.py -v --tb=short
    # Or:      pytest test_sales_api.py -v -s (with print statements)
    
    print("Run tests with: pytest test_sales_api.py -v")
    print("\nTo run specific test:")
    print("  pytest test_sales_api.py::TestSalesAPIOptimized::test_create_transaction_success -v")
    print("\nTo run with coverage:")
    print("  pytest test_sales_api.py --cov=sales_api --cov-report=html")
    print("\nTo run with detailed output:")
    print("  pytest test_sales_api.py -v -s --tb=long")
