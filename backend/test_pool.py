"""
Test script to verify connection pooling behavior
Run: docker compose exec backend python test_pool.py
"""

import requests
import time
from concurrent.futures import ThreadPoolExecutor
import sys

def test_concurrent_requests(num_requests=20):
    """Test connection pool with concurrent requests"""
    print(f"\n🚀 Testing {num_requests} concurrent requests...")
    
    base_url = "http://localhost:8000/api/v1/customers"
    
    def make_request(i):
        try:
            start = time.time()
            response = requests.get(base_url)
            duration = time.time() - start
            status = response.status_code
            return f"Request {i:2d}: Status {status} - {duration:.3f}s"
        except Exception as e:
            return f"Request {i:2d}: Error - {e}"
    
    # Make concurrent requests
    with ThreadPoolExecutor(max_workers=num_requests) as executor:
        results = list(executor.map(make_request, range(num_requests)))
    
    # Print results
    for result in results[:10]:  # Show first 10
        print(f"  {result}")
    if num_requests > 10:
        print(f"  ... and {num_requests - 10} more")
    
    # Check pool status
    try:
        pool_status = requests.get("http://localhost:8000/api/v1/db/pool-status")
        if pool_status.status_code == 200:
            print(f"\n📊 Connection Pool Status:")
            status = pool_status.json()
            print(f"  - Total connections: {status.get('total_connections', 'N/A')}")
            print(f"  - Checked out: {status.get('checked_out_connections', 'N/A')}")
            print(f"  - Checked in: {status.get('checked_in_connections', 'N/A')}")
            print(f"  - Pool size: {status.get('pool_size', 'N/A')}")
    except Exception as e:
        print(f"⚠️  Could not get pool status: {e}")

if __name__ == "__main__":
    print("Testing Database Connection Pooling")
    print("=" * 50)
    
    # Wait for backend to be ready
    print("Waiting for backend to be ready...")
    for i in range(10):
        try:
            requests.get("http://localhost:8000/health", timeout=2)
            break
        except:
            time.sleep(1)
    else:
        print("❌ Backend not responding. Make sure it's running.")
        sys.exit(1)
    
    print("✅ Backend is ready\n")
    
    # Run tests
    test_concurrent_requests(5)
    test_concurrent_requests(10)
    test_concurrent_requests(20)
    
    print("\n✅ Connection pooling test complete")
