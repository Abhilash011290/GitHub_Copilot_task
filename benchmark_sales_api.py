"""
Sales API Benchmark Module.

This module provides benchmarking utilities for testing the performance
of sales transaction ingestion and analytics endpoints under concurrent load.
"""

import time
import json
import random
import threading
from typing import List, Dict, Any
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Configuration constants
DEFAULT_TIMEOUT = 10  # seconds
MAX_RETRIES = 3
PRODUCTS_RANGE = 50
CUSTOMERS_RANGE = 200
MAX_AMOUNT = 500.0


def create_session() -> requests.Session:
    """
    Create a requests session with connection pooling and retry logic.
    
    Returns:
        Configured requests.Session with retry strategy.
    """
    session = requests.Session()
    retry_strategy = Retry(
        total=MAX_RETRIES,
        backoff_factor=0.3,
        status_forcelist=[429, 500, 502, 503, 504],
    )
    adapter = HTTPAdapter(max_retries=retry_strategy, pool_connections=10, pool_maxsize=10)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session


def produce_transactions(base_url: str, count: int, session: requests.Session = None) -> List[str]:
    """
    Generate and POST transaction data to the API.
    
    Args:
        base_url: Base URL of the API server.
        count: Number of transactions to generate.
        session: Optional requests session for connection reuse.
    
    Returns:
        List of successfully created transaction IDs.
    """
    if session is None:
        session = create_session()
    
    ids = []
    timestamp_ms = int(time.time() * 1000)
    
    for i in range(count):
        tx_id = f"btx-{i}-{timestamp_ms}"
        payload = {
            "id": tx_id,
            "product_id": f"p{random.randint(1, PRODUCTS_RANGE)}",
            "customer_id": f"c{random.randint(1, CUSTOMERS_RANGE)}",
            "amount": round(random.random() * MAX_AMOUNT, 2),
            "timestamp": "2025-01-01T00:00:00",
        }
        try:
            r = session.post(
                f"{base_url}/transactions",
                json=payload,
                timeout=DEFAULT_TIMEOUT
            )
            if r.status_code == 201:
                ids.append(tx_id)
        except requests.exceptions.RequestException as e:
            print(f"Request failed for {tx_id}: {e}")
    
    return ids


def benchmark(base_url: str, total: int = 5000, concurrency: int = 10) -> Dict[str, Any]:
    """
    Run a comprehensive benchmark of the sales API.
    
    Tests both data ingestion performance under concurrent load and
    analytics endpoint response times.
    
    Args:
        base_url: Base URL of the API server.
        total: Total number of transactions to create.
        concurrency: Number of concurrent threads for ingestion.
    
    Returns:
        Dictionary containing benchmark metrics.
    """
    start = time.time()

    # Concurrent producers with shared sessions for connection pooling
    threads = []
    results = []
    per_thread = total // concurrency
    
    def worker(url: str, count: int):
        """Worker function that stores results for thread-safe collection."""
        session = create_session()
        ids = produce_transactions(url, count, session)
        results.append(ids)
    
    for _ in range(concurrency):
        t = threading.Thread(target=worker, args=(base_url, per_thread))
        t.start()
        threads.append(t)
    
    for t in threads:
        t.join()

    mid = time.time()
    total_created = sum(len(r) for r in results)
    
    # Analytics endpoints latency with shared session and error handling
    session = create_session()
    try:
        r1 = session.get(f"{base_url}/analytics/totals-per-product", timeout=DEFAULT_TIMEOUT)
        r2 = session.get(f"{base_url}/analytics/top-customers?n=10", timeout=DEFAULT_TIMEOUT)
        r3 = session.get(f"{base_url}/transactions?product_id=p1", timeout=DEFAULT_TIMEOUT)
        
        metrics = {
            "total_transactions_attempted": total,
            "total_transactions_created": total_created,
            "ingest_seconds": round(mid - start, 4),
            "analytics_seconds": round(time.time() - mid, 4),
            "transactions_per_second": round(total_created / (mid - start), 2) if mid > start else 0,
            "totals_products_count": len(r1.json()) if r1.status_code == 200 else 0,
            "top_customers_count": len(r2.json()) if r2.status_code == 200 else 0,
            "p1_filtered_count": len(r3.json()) if r3.status_code == 200 else 0,
        }
    except requests.exceptions.RequestException as e:
        print(f"Analytics request failed: {e}")
        metrics = {
            "total_transactions_attempted": total,
            "total_transactions_created": total_created,
            "ingest_seconds": round(mid - start, 4),
            "error": str(e),
        }
    finally:
        session.close()
    
    print(json.dumps(metrics, indent=2))
    return metrics


if __name__ == "__main__":
    BASE_URL = "http://127.0.0.1:5000"
    # Ensure server is running: python sales_analytics.py
    print("Starting benchmark...")
    benchmark(base_url=BASE_URL, total=5000, concurrency=10)
