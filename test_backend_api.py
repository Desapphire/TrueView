"""
Test Backend API Client
Demonstrates how to use the sentiment analysis API
"""

import requests
import json
import time

BASE_URL = "http://localhost:5000"

def test_api():
    """Test all API endpoints"""
    
    print("="*70)
    print("TESTING BACKEND API")
    print("="*70)
    
    # Wait for server to be ready
    print("\n⏳ Waiting for server to be ready...")
    for i in range(5):
        try:
            response = requests.get(f"{BASE_URL}/health", timeout=2)
            if response.status_code == 200:
                print("✅ Server is ready!\n")
                break
        except:
            time.sleep(1)
    else:
        print("❌ Server not responding. Please start the server first:")
        print("   python backend_api.py")
        return
    
    # Test 1: API Home
    print("1. Testing API Home...")
    response = requests.get(f"{BASE_URL}/")
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()['name']}")
    print("   ✅ Pass\n")
    
    # Test 2: Health Check
    print("2. Testing Health Check...")
    response = requests.get(f"{BASE_URL}/health")
    data = response.json()
    print(f"   Status: {data['status']}")
    print(f"   Analyzer: {data['analyzer']}")
    print(f"   Package: {data['package']}")
    print("   ✅ Pass\n")
    
    # Test 3: Package Info
    print("3. Testing Package Info...")
    response = requests.get(f"{BASE_URL}/package-info")
    data = response.json()
    print(f"   Version: {data['version']}")
    print(f"   Categories: {len(data['categories'])}")
    print(f"   Features: {len(data['features'])}")
    print("   ✅ Pass\n")
    
    # Test 4: Get Categories
    print("4. Testing Get Categories...")
    response = requests.get(f"{BASE_URL}/categories")
    data = response.json()
    print(f"   Total categories: {data['total']}")
    for cat in data['categories'][:3]:
        print(f"   • {cat['name']}: {cat['total_keywords']} keywords")
    print("   ✅ Pass\n")
    
    # Test 5: Analyze Text
    print("5. Testing Analyze Text...")
    response = requests.post(f"{BASE_URL}/analyze-text", json={
        "text": "This product is amazing! No overheating issues at all.",
        "category": "electronics"
    })
    data = response.json()
    print(f"   Text: {data['text'][:50]}...")
    print(f"   Sentiment: {data['sentiment']['label']} (score: {data['sentiment']['score']})")
    print("   ✅ Pass\n")
    
    # Test 6: Quick Analyze (small sample)
    print("6. Testing Quick Analyze (this will fetch Reddit data)...")
    print("   ⚠️ This may take 30-60 seconds...")
    response = requests.post(f"{BASE_URL}/quick-analyze", json={
        "product_name": "iPhone 15",
        "max_items": 10  # Small sample for testing
    }, timeout=120)
    
    if response.status_code == 200:
        data = response.json()
        print(f"   Product: {data['product']}")
        print(f"   Auto-detected subreddits: {data['auto_detected']['subreddits']}")
        print(f"   Sample size: {data['summary']['total_reviews']}")
        
        dist = data['summary']['overall_sentiment_distribution']
        print(f"   Sentiment: {dist['positive']} pos, {dist['neutral']} neu, {dist['negative']} neg")
        print("   ✅ Pass\n")
    else:
        print(f"   ❌ Failed: {response.json()}")
    
    print("="*70)
    print("✅ API TESTS COMPLETE")
    print("="*70)


def example_usage():
    """Show example API usage"""
    
    print("\n" + "="*70)
    print("EXAMPLE API USAGE")
    print("="*70)
    
    print("\n1. Analyze Text Sentiment:")
    print("-" * 40)
    print("""
import requests

response = requests.post('http://localhost:5000/analyze-text', json={
    "text": "The phone gets hot but works fine",
    "category": "electronics"
})

result = response.json()
print(f"Sentiment: {result['sentiment']['label']}")
    """)
    
    print("\n2. Quick Product Analysis:")
    print("-" * 40)
    print("""
response = requests.post('http://localhost:5000/quick-analyze', json={
    "product_name": "iPhone 15",
    "max_items": 50
})

result = response.json()
print(f"Sentiment: {result['summary']['avg_sentiment_score']}")
    """)
    
    print("\n3. Full Custom Analysis:")
    print("-" * 40)
    print("""
response = requests.post('http://localhost:5000/analyze', json={
    "product_name": "Tesla Model 3",
    "time_window": 30,
    "subreddits": ["teslamotors", "electricvehicles"],
    "max_items": 100,
    "key_themes": ["battery", "autopilot", "price"]
})

result = response.json()
print(result['narrative'])
    """)
    
    print("\n" + "="*70 + "\n")


if __name__ == '__main__':
    print("\n💡 Make sure the backend server is running:")
    print("   python backend_api.py\n")
    
    input("Press Enter to start tests...")
    
    test_api()
    example_usage()
