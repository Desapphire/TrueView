#!/usr/bin/env python3
"""
Test script for the Sentiment Analysis API
Run this to test all API endpoints
"""

import requests
import json
import time

# API base URL
BASE_URL = "http://localhost:5000"

def test_health():
    """Test health check endpoint"""
    print("🔍 Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_home():
    """Test home endpoint"""
    print("\n🏠 Testing home endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Home endpoint failed: {e}")
        return False

def test_analyze_single():
    """Test single text sentiment analysis"""
    print("\n📝 Testing single text analysis...")
    
    test_texts = [
        "I love this product! It's amazing!",
        "This is terrible and I hate it.",
        "The weather is okay today.",
        "I'm so excited about the new features!",
        "This service is completely broken."
    ]
    
    for text in test_texts:
        try:
            payload = {"text": text}
            response = requests.post(f"{BASE_URL}/analyze", json=payload)
            print(f"Text: '{text}'")
            print(f"Status: {response.status_code}")
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            print("-" * 50)
        except Exception as e:
            print(f"❌ Analysis failed for '{text}': {e}")

def test_analyze_batch():
    """Test batch text sentiment analysis"""
    print("\n📚 Testing batch analysis...")
    
    test_texts = [
        "I love this!",
        "This is terrible.",
        "It's okay.",
        "Amazing product!",
        "Not good at all."
    ]
    
    try:
        payload = {"texts": test_texts}
        response = requests.post(f"{BASE_URL}/analyze-batch", json=payload)
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Batch analysis failed: {e}")
        return False

def test_collect_reddit():
    """Test Reddit data collection"""
    print("\n🔴 Testing Reddit data collection...")
    
    try:
        payload = {
            "subreddits": ["technology"],
            "limit": 5  # Small limit for testing
        }
        response = requests.post(f"{BASE_URL}/collect-reddit", json=payload)
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Reddit collection failed: {e}")
        return False

def test_retrain():
    """Test model retraining"""
    print("\n🔄 Testing model retraining...")
    
    try:
        response = requests.post(f"{BASE_URL}/retrain")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Model retraining failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting API Tests...")
    print("=" * 60)
    
    # Wait a moment for server to be ready
    print("⏳ Waiting for server to be ready...")
    time.sleep(2)
    
    # Test endpoints
    tests = [
        ("Health Check", test_health),
        ("Home Endpoint", test_home),
        ("Single Analysis", test_analyze_single),
        ("Batch Analysis", test_analyze_batch),
        ("Reddit Collection", test_collect_reddit),
        ("Model Retraining", test_retrain)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nTotal: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("🎉 All tests passed!")
    else:
        print("⚠️ Some tests failed. Check the output above.")

if __name__ == "__main__":
    main()






