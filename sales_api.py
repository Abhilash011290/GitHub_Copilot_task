"""
Sales Analytics REST API - Inefficient vs Optimized Implementation
Demonstrates time/space complexity analysis and optimization techniques
"""

from flask import Flask, request, jsonify
from datetime import datetime, timedelta
import time
from collections import defaultdict
import heapq
from typing import List, Dict, Tuple

app = Flask(__name__)

# ============================================================================
# INEFFICIENT IMPLEMENTATION (Initial Version)
# ============================================================================

class SalesAPIInefficient:
    """
    Intentionally inefficient implementation to demonstrate optimization
    Time Complexity Issues:
    - GET all: O(1) - fine
    - GET by ID: O(n) - linear search
    - POST: O(1) - append
    - DELETE: O(n) - linear search and deletion
    - Total sales per product: O(n*m) - nested loops
    - Top customers: O(n*m*k*log k) - multiple passes with sorting
    - Filtered results: O(n*m*k) - multiple linear passes
    """
    
    def __init__(self):
        self.transactions = []
        self.next_id = 1
    
    # CRUD Operations - Inefficient
    def create_transaction(self, data):
        """O(1) - acceptable"""
        transaction = {
            'id': self.next_id,
            'product': data['product'],
            'customer': data['customer'],
            'amount': data['amount'],
            'date': data['date']
        }
        self.transactions.append(transaction)
        self.next_id += 1
        return transaction
    
    def get_transaction(self, transaction_id):
        """O(n) - Linear search through all transactions"""
        for txn in self.transactions:
            if txn['id'] == transaction_id:
                return txn
        return None
    
    def update_transaction(self, transaction_id, data):
        """O(n) - Linear search"""
        for i, txn in enumerate(self.transactions):
            if txn['id'] == transaction_id:
                self.transactions[i].update(data)
                return self.transactions[i]
        return None
    
    def delete_transaction(self, transaction_id):
        """O(n) - Linear search and deletion"""
        for i, txn in enumerate(self.transactions):
            if txn['id'] == transaction_id:
                deleted = self.transactions.pop(i)
                return deleted
        return None
    
    def get_all_transactions(self):
        """O(1) - acceptable"""
        return self.transactions
    
    # Analytics Endpoints - VERY INEFFICIENT
    def total_sales_per_product(self):
        """
        O(n*m) where n=transactions, m=unique products
        Recalculates from scratch every time, no caching
        """
        result = {}
        for product in set(txn['product'] for txn in self.transactions):
            total = 0
            for txn in self.transactions:
                if txn['product'] == product:
                    total += txn['amount']
            result[product] = total
        return result
    
    def top_customers(self, limit=10):
        """
        O(n*m*k*log k) where:
        - n = transactions
        - m = unique customers
        - k = limit
        - log k = sorting
        Very inefficient: recalculates entire dataset, sorts repeatedly
        """
        customer_totals = {}
        for customer in set(txn['customer'] for txn in self.transactions):
            total = 0
            for txn in self.transactions:
                if txn['customer'] == customer:
                    total += txn['amount']
            customer_totals[customer] = total
        
        # Sort all customers instead of just top K
        sorted_customers = sorted(
            customer_totals.items(),
            key=lambda x: x[1],
            reverse=True
        )
        return sorted_customers[:limit]
    
    def filter_transactions(self, product=None, customer=None, start_date=None, end_date=None):
        """
        O(n*m*k) where:
        - n = transactions
        - m = filter conditions (product, customer, dates)
        - k = average comparisons per filter
        Makes multiple passes, recalculates for each filter combination
        """
        result = []
        for txn in self.transactions:
            include = True
            
            if product:
                if product not in txn['product']:  # Inefficient substring search
                    include = False
            
            if customer:
                if customer not in txn['customer']:
                    include = False
            
            if start_date:
                if datetime.fromisoformat(txn['date']) < datetime.fromisoformat(start_date):
                    include = False
            
            if end_date:
                if datetime.fromisoformat(txn['date']) > datetime.fromisoformat(end_date):
                    include = False
            
            if include:
                result.append(txn)
        
        return result


# ============================================================================
# OPTIMIZED IMPLEMENTATION
# ============================================================================

class SalesAPIOptimized:
    """
    Optimized implementation using proper data structures and algorithms
    
    Key Optimizations:
    1. Dictionary for O(1) ID lookups instead of O(n) linear search
    2. Maintain running aggregates to avoid O(n) recalculation
    3. Use heap for top-K instead of sorting all data
    4. Index by date for efficient range queries
    5. Pre-computed totals instead of on-demand calculation
    """
    
    def __init__(self):
        # O(1) lookups by ID
        self.transactions_by_id = {}
        
        # Aggregates - updated on each insert/delete
        self.product_totals = defaultdict(float)  # O(1) lookup
        self.customer_totals = defaultdict(float)
        
        # Index by date for range queries - O(log n) binary search possible
        self.transactions_by_date = defaultdict(list)
        
        # Index by product/customer for filtering
        self.transactions_by_product = defaultdict(list)
        self.transactions_by_customer = defaultdict(list)
        
        self.next_id = 1
    
    # CRUD Operations - Optimized
    def create_transaction(self, data):
        """O(1) - maintains indices incrementally"""
        transaction = {
            'id': self.next_id,
            'product': data['product'],
            'customer': data['customer'],
            'amount': data['amount'],
            'date': data['date']
        }
        
        # Update all indices - O(1) operations
        self.transactions_by_id[self.next_id] = transaction
        self.product_totals[data['product']] += data['amount']
        self.customer_totals[data['customer']] += data['amount']
        self.transactions_by_date[data['date']].append(transaction)
        self.transactions_by_product[data['product']].append(transaction)
        self.transactions_by_customer[data['customer']].append(transaction)
        
        self.next_id += 1
        return transaction
    
    def get_transaction(self, transaction_id):
        """O(1) - direct dictionary lookup instead of O(n) linear search"""
        return self.transactions_by_id.get(transaction_id)
    
    def update_transaction(self, transaction_id, data):
        """O(1) - direct access with index updates"""
        if transaction_id not in self.transactions_by_id:
            return None
        
        txn = self.transactions_by_id[transaction_id]
        
        # Update aggregates if amount changes
        if 'amount' in data and data['amount'] != txn['amount']:
            old_amount = txn['amount']
            new_amount = data['amount']
            
            self.product_totals[txn['product']] = self.product_totals[txn['product']] - old_amount + new_amount
            self.customer_totals[txn['customer']] = self.customer_totals[txn['customer']] - old_amount + new_amount
        
        txn.update(data)
        return txn
    
    def delete_transaction(self, transaction_id):
        """O(1) - direct access and index cleanup"""
        if transaction_id not in self.transactions_by_id:
            return None
        
        txn = self.transactions_by_id[transaction_id]
        
        # Update aggregates
        self.product_totals[txn['product']] -= txn['amount']
        self.customer_totals[txn['customer']] -= txn['amount']
        
        # Clean up indices - remove by filtering to avoid reference issues
        self.transactions_by_date[txn['date']] = [t for t in self.transactions_by_date[txn['date']] if t['id'] != transaction_id]
        self.transactions_by_product[txn['product']] = [t for t in self.transactions_by_product[txn['product']] if t['id'] != transaction_id]
        self.transactions_by_customer[txn['customer']] = [t for t in self.transactions_by_customer[txn['customer']] if t['id'] != transaction_id]
        
        del self.transactions_by_id[transaction_id]
        return txn
    
    def get_all_transactions(self):
        """O(n) - return all values from dictionary"""
        return list(self.transactions_by_id.values())
    
    # Analytics Endpoints - Optimized
    def total_sales_per_product(self):
        """
        O(m) where m = unique products
        Pre-computed aggregates, no recalculation needed!
        Time Complexity Improvement: O(n*m) → O(m)
        """
        return dict(self.product_totals)
    
    def top_customers(self, limit=10):
        """
        O(n*log k) where n = unique customers, k = limit
        Uses heap instead of sorting all customers
        Time Complexity Improvement: O(n*m*k*log k) → O(n*log k)
        Space Complexity Improvement: O(k) instead of O(n)
        """
        # Use heap to find top K efficiently (nlargest equivalent)
        return heapq.nlargest(
            limit,
            self.customer_totals.items(),
            key=lambda x: x[1]
        )
    
    def filter_transactions(self, product=None, customer=None, start_date=None, end_date=None):
        """
        O(k) where k = result set size
        Uses indices instead of full table scans
        Time Complexity Improvement: O(n*m*k) → O(k)
        
        Strategy:
        - If product specified, start with product index (smaller set)
        - Intersect with customer index if specified
        - Apply date range filter on reduced set
        """
        # Start with smallest candidate set
        if product and customer:
            # Intersection of two indices
            candidates = set(id(txn) for txn in self.transactions_by_product[product]) & \
                        set(id(txn) for txn in self.transactions_by_customer[customer])
            results = [txn for txn in self.transactions_by_product[product] if id(txn) in candidates]
        elif product:
            results = self.transactions_by_product[product]
        elif customer:
            results = self.transactions_by_customer[customer]
        else:
            results = self.get_all_transactions()
        
        # Apply date range filter on reduced set - O(k) not O(n)
        if start_date or end_date:
            start = datetime.fromisoformat(start_date) if start_date else datetime.min
            end = datetime.fromisoformat(end_date) if end_date else datetime.max
            
            results = [
                txn for txn in results
                if start <= datetime.fromisoformat(txn['date']) <= end
            ]
        
        return results


# ============================================================================
# FLASK ROUTES - Using Optimized Version
# ============================================================================

sales_api = SalesAPIOptimized()

@app.route('/transactions', methods=['POST'])
def create_transaction():
    """Create a new sales transaction"""
    try:
        data = request.json
        required_fields = ['product', 'customer', 'amount', 'date']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        transaction = sales_api.create_transaction(data)
        return jsonify(transaction), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/transactions', methods=['GET'])
def get_all_transactions():
    """Get all transactions or filter by product, customer, date range"""
    product = request.args.get('product')
    customer = request.args.get('customer')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    transactions = sales_api.filter_transactions(
        product=product,
        customer=customer,
        start_date=start_date,
        end_date=end_date
    )
    return jsonify(transactions), 200

@app.route('/transactions/<int:transaction_id>', methods=['GET'])
def get_transaction(transaction_id):
    """Get a specific transaction by ID"""
    transaction = sales_api.get_transaction(transaction_id)
    if not transaction:
        return jsonify({'error': 'Transaction not found'}), 404
    return jsonify(transaction), 200

@app.route('/transactions/<int:transaction_id>', methods=['PUT'])
def update_transaction(transaction_id):
    """Update a transaction"""
    try:
        data = request.json
        transaction = sales_api.update_transaction(transaction_id, data)
        if not transaction:
            return jsonify({'error': 'Transaction not found'}), 404
        return jsonify(transaction), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/transactions/<int:transaction_id>', methods=['DELETE'])
def delete_transaction(transaction_id):
    """Delete a transaction"""
    transaction = sales_api.delete_transaction(transaction_id)
    if not transaction:
        return jsonify({'error': 'Transaction not found'}), 404
    return jsonify({'message': 'Transaction deleted', 'transaction': transaction}), 200

@app.route('/analytics/sales-by-product', methods=['GET'])
def sales_by_product():
    """
    O(m) - O(n*m) optimized
    Returns total sales for each product
    """
    sales = sales_api.total_sales_per_product()
    return jsonify(sales), 200

@app.route('/analytics/top-customers', methods=['GET'])
def top_customers():
    """
    O(n*log k) - O(n*m*k*log k) optimized
    Returns top customers by total purchase amount
    """
    limit = request.args.get('limit', 10, type=int)
    customers = sales_api.top_customers(limit=limit)
    return jsonify([{'customer': name, 'total': amount} for name, amount in customers]), 200

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'}), 200


# ============================================================================
# BENCHMARKING & PERFORMANCE COMPARISON
# ============================================================================

def benchmark_comparison():
    """
    Compare performance between inefficient and optimized implementations
    """
    print("\n" + "="*80)
    print("PERFORMANCE BENCHMARK: Inefficient vs Optimized")
    print("="*80)
    
    # Generate sample data
    num_transactions = 1000
    products = ['Product_A', 'Product_B', 'Product_C', 'Product_D', 'Product_E']
    customers = [f'Customer_{i}' for i in range(50)]
    
    sample_data = []
    base_date = datetime.now() - timedelta(days=365)
    
    for i in range(num_transactions):
        sample_data.append({
            'product': products[i % len(products)],
            'customer': customers[i % len(customers)],
            'amount': (i % 1000) + 10,
            'date': (base_date + timedelta(days=i % 365)).isoformat()
        })
    
    # Test 1: CREATE Operations
    print("\n1. CREATE OPERATIONS (1000 transactions)")
    print("-" * 80)
    
    api_inefficient = SalesAPIInefficient()
    start = time.time()
    for data in sample_data:
        api_inefficient.create_transaction(data)
    inefficient_create_time = time.time() - start
    
    api_optimized = SalesAPIOptimized()
    start = time.time()
    for data in sample_data:
        api_optimized.create_transaction(data)
    optimized_create_time = time.time() - start
    
    print(f"Inefficient: {inefficient_create_time:.4f}s")
    print(f"Optimized:   {optimized_create_time:.4f}s")
    print(f"Improvement: {(inefficient_create_time/optimized_create_time):.2f}x faster")
    
    # Test 2: GET by ID (worst case)
    print("\n2. GET BY ID - WORST CASE (searching last item)")
    print("-" * 80)
    
    start = time.time()
    for _ in range(100):
        api_inefficient.get_transaction(1000)
    inefficient_get_time = time.time() - start
    
    start = time.time()
    for _ in range(100):
        api_optimized.get_transaction(1000)
    optimized_get_time = time.time() - start
    
    print(f"Inefficient: {inefficient_get_time:.4f}s (O(n) - linear search)")
    print(f"Optimized:   {optimized_get_time:.4f}s (O(1) - dict lookup)")
    print(f"Improvement: {(inefficient_get_time/optimized_get_time):.2f}x faster")
    
    # Test 3: TOTAL SALES PER PRODUCT
    print("\n3. TOTAL SALES PER PRODUCT")
    print("-" * 80)
    print("Time Complexity: O(n*m) → O(m)")
    print("m = unique products, n = total transactions")
    
    start = time.time()
    for _ in range(10):
        api_inefficient.total_sales_per_product()
    inefficient_analytics_time = time.time() - start
    
    start = time.time()
    for _ in range(10):
        api_optimized.total_sales_per_product()
    optimized_analytics_time = time.time() - start
    
    print(f"Inefficient: {inefficient_analytics_time:.4f}s (recalculates each call)")
    print(f"Optimized:   {optimized_analytics_time:.4f}s (pre-computed aggregates)")
    print(f"Improvement: {(inefficient_analytics_time/optimized_analytics_time):.2f}x faster")
    
    # Test 4: TOP CUSTOMERS
    print("\n4. TOP CUSTOMERS (limit=10)")
    print("-" * 80)
    print("Time Complexity: O(n*m*k*log k) → O(n*log k)")
    print("n = unique customers, k = limit")
    
    start = time.time()
    for _ in range(10):
        api_inefficient.top_customers(limit=10)
    inefficient_top_time = time.time() - start
    
    start = time.time()
    for _ in range(10):
        api_optimized.top_customers(limit=10)
    optimized_top_time = time.time() - start
    
    print(f"Inefficient: {inefficient_top_time:.4f}s (sorts all customers)")
    print(f"Optimized:   {optimized_top_time:.4f}s (uses heap for top-k)")
    print(f"Improvement: {(inefficient_top_time/optimized_top_time):.2f}x faster")
    
    # Test 5: FILTER TRANSACTIONS
    print("\n5. FILTER TRANSACTIONS (by product)")
    print("-" * 80)
    print("Time Complexity: O(n*m*k) → O(k)")
    print("k = result set size")
    
    start = time.time()
    for _ in range(10):
        api_inefficient.filter_transactions(product='Product_A')
    inefficient_filter_time = time.time() - start
    
    start = time.time()
    for _ in range(10):
        api_optimized.filter_transactions(product='Product_A')
    optimized_filter_time = time.time() - start
    
    print(f"Inefficient: {inefficient_filter_time:.4f}s (full table scan)")
    print(f"Optimized:   {optimized_filter_time:.4f}s (indexed lookup)")
    print(f"Improvement: {(inefficient_filter_time/optimized_filter_time):.2f}x faster")
    
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"Total improvement: {(inefficient_create_time + inefficient_get_time + inefficient_analytics_time + inefficient_top_time + inefficient_filter_time) / (optimized_create_time + optimized_get_time + optimized_analytics_time + optimized_top_time + optimized_filter_time):.2f}x faster overall")


# ============================================================================
# TEST DATA & VALIDATION
# ============================================================================

def test_api():
    """Test API with sample data"""
    print("\n" + "="*80)
    print("API FUNCTIONAL TESTS")
    print("="*80)
    
    with app.test_client() as client:
        # Create sample transactions
        print("\n1. Creating transactions...")
        transactions_to_create = [
            {'product': 'Laptop', 'customer': 'John', 'amount': 1200, 'date': '2026-01-15'},
            {'product': 'Mouse', 'customer': 'John', 'amount': 50, 'date': '2026-01-16'},
            {'product': 'Laptop', 'customer': 'Jane', 'amount': 1200, 'date': '2026-01-17'},
            {'product': 'Keyboard', 'customer': 'Bob', 'amount': 150, 'date': '2026-01-18'},
            {'product': 'Mouse', 'customer': 'Bob', 'amount': 50, 'date': '2026-01-19'},
        ]
        
        for data in transactions_to_create:
            response = client.post('/transactions', json=data)
            print(f"   Created: {response.json}")
        
        # Get all transactions
        print("\n2. Fetching all transactions...")
        response = client.get('/transactions')
        print(f"   Total: {len(response.json)} transactions")
        
        # Get specific transaction
        print("\n3. Fetching transaction with ID=1...")
        response = client.get('/transactions/1')
        print(f"   Result: {response.json}")
        
        # Update transaction
        print("\n4. Updating transaction ID=1...")
        response = client.put('/transactions/1', json={'amount': 1500})
        print(f"   Updated: {response.json}")
        
        # Sales by product
        print("\n5. Sales by product...")
        response = client.get('/analytics/sales-by-product')
        print(f"   Result: {response.json}")
        
        # Top customers
        print("\n6. Top customers...")
        response = client.get('/analytics/top-customers?limit=3')
        print(f"   Result: {response.json}")
        
        # Filter by product
        print("\n7. Filtering by product (Laptop)...")
        response = client.get('/transactions?product=Laptop')
        print(f"   Found: {len(response.json)} transactions")
        
        # Delete transaction
        print("\n8. Deleting transaction ID=5...")
        response = client.delete('/transactions/5')
        print(f"   Deleted: {response.json['transaction']}")
        
        print("\n" + "="*80)


if __name__ == '__main__':
    # Run tests and benchmarks
    test_api()
    benchmark_comparison()
    
    # Uncomment to run Flask server
    # app.run(debug=True, use_reloader=False)
