"""
Test script to verify connection pooling behavior
Run: docker compose exec backend python test_pool.py
"""

import asyncio
import httpx
import time
from concurrent.futures import ThreadPoolExecutor
import requests

def test_concurrent_requests(num_requests=20):
    """Test connection pool with concurrent requests"""
    print(f"\n🚀 Testing {num_requests} concurrent requests...")
    
    base_url = "http://localhost:8000/api/v1/customers"
    
    def make_request(i):
        try:
            start = time.time()
            response = requests.get(base_url)
            duration = time.time() - start
            return f"Request {i}: Status {response.status_code} - {duration:.3f}s"
        except Exception as e:
            return f"Request {i}: Error - {e}"
    
    # Make concurrent requests
    with ThreadPoolExecutor(max_workers=num_requests) as executor:
        results = list(executor.map(make_request, range(num_requests)))
    
    # Print results
    for result in results[:5]:  # Show first 5
        print(f"  {result}")
    if num_requests > 5:
        print(f"  ... and {num_requests - 5} more")
    
    # Check pool status
    try:
        pool_status = requests.get("http://localhost:8000/api/v1/db/pool-status")
        if pool_status.status_code == 200:
            print(f"\n📊 Connection Pool Status:")
            status = pool_status.json()
            print(f"  - Total connections: {status.get('total_connections', 'N/A')}")
            print(f"  - Checked out: {status.get('checked_out_connections', 'N/A')}")
            print(f"  - Checked in: {status.get('checked_in_connections', 'N/A')}")
    except:
        pass

if __name__ == "__main__":
    print("Testing Database Connection Pooling")
    print("=" * 40)
    
    # First, check pool status
    try:
        status = requests.get("http://localhost:8000/api/v1/db/pool-status")
        if status.status_code == 200:
            print("Initial Pool Status:", status.json())
    except:
        print("⚠️  Pool status endpoint not available")
    
    # Run tests
    test_concurrent_requests(10)
    test_concurrent_requests(20)
    
    print("\n✅ Connection pooling test complete")
