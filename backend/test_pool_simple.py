"""
Simple connection pool test using only Python standard library
No external dependencies required!
"""

import urllib.request
import urllib.error
import json
import time
from concurrent.futures import ThreadPoolExecutor

def test_endpoint(url, name):
    """Test a single endpoint"""
    try:
        start = time.time()
        with urllib.request.urlopen(url, timeout=5) as response:
            data = response.read()
            duration = time.time() - start
            return {"name": name, "status": response.status, "duration": duration, "error": None}
    except Exception as e:
        return {"name": name, "status": None, "duration": 0, "error": str(e)}

def test_concurrent_requests(num_requests=10):
    """Test connection pool with concurrent requests"""
    print(f"\n🚀 Testing {num_requests} concurrent requests...")
    
    base_url = "http://localhost:8000/api/v1/customers"
    
    with ThreadPoolExecutor(max_workers=num_requests) as executor:
        futures = [executor.submit(test_endpoint, base_url, f"req-{i}") for i in range(num_requests)]
        results = [f.result() for f in futures]
    
    # Summarize results
    success_count = sum(1 for r in results if r["status"] == 200)
    error_count = sum(1 for r in results if r["error"] is not None)
    
    print(f"  ✓ Successful: {success_count}")
    print(f"  ✗ Failed: {error_count}")
    
    if success_count > 0:
        avg_duration = sum(r["duration"] for r in results if r["status"] == 200) / success_count
        print(f"  ⏱ Average response time: {avg_duration:.3f}s")
    
    # Get pool status
    try:
        with urllib.request.urlopen("http://localhost:8000/api/v1/db/pool-status") as response:
            pool_status = json.loads(response.read().decode())
            if pool_status:
                print(f"\n📊 Connection Pool Status:")
                print(f"  - Total connections: {pool_status.get('total_connections', 'N/A')}")
                print(f"  - Checked out: {pool_status.get('checked_out_connections', 'N/A')}")
                print(f"  - Checked in: {pool_status.get('checked_in_connections', 'N/A')}")
    except Exception as e:
        print(f"⚠️  Could not get pool status: {e}")

def test_database_health():
    """Test database health endpoint"""
    print(f"\n🏥 Testing Database Health...")
    try:
        with urllib.request.urlopen("http://localhost:8000/api/v1/db/health") as response:
            data = json.loads(response.read().decode())
            print(f"  ✓ Status: {data.get('status')}")
            if 'pool_status' in data:
                print(f"  ✓ Pool active: {data['pool_status'].get('status')}")
            return True
    except Exception as e:
        print(f"  ✗ Health check failed: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("CRM Database Connection Pooling Test")
    print("=" * 60)
    
    # Test database health first
    if not test_database_health():
        print("\n⚠️  Database health check failed. Make sure backend is running.")
        exit(1)
    
    # Run tests
    test_concurrent_requests(5)
    test_concurrent_requests(10)
    test_concurrent_requests(20)
    
    print("\n✅ Connection pooling test complete")
    print("\n💡 Tip: Run 'curl http://localhost:8000/api/v1/db/pool-status' to see pool status")
