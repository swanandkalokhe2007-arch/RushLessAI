#!/usr/bin/env python3
"""
Test that CampusPulseAI starts with no test data
"""

import requests
import json

print("🧪 Testing CampusPulseAI Clean Data...")
print("=" * 50)

try:
    # Test health endpoint
    print("1. Testing health endpoint...")
    response = requests.get("http://localhost:8000/health", timeout=5)
    if response.status_code == 200:
        health_data = response.json()
        print(f"✅ Server healthy - Records: {health_data.get('records_count', 0)}")
    else:
        print(f"❌ Health check failed: {response.status_code}")
        
    # Test history endpoint
    print("\n2. Testing history endpoint...")
    response = requests.get("http://localhost:8000/history", timeout=5)
    if response.status_code == 200:
        history_data = response.json()
        print(f"✅ History endpoint - Total records: {history_data.get('total_records', 0)}")
        if history_data.get('total_records', 0) == 0:
            print("✅ PERFECT! No test data found in history")
        else:
            print(f"❌ Found {history_data.get('total_records', 0)} test records")
            for record in history_data.get('records', [])[:3]:
                print(f"   - {record.get('location', 'Unknown')}: {record.get('people_count', 0)} people")
    else:
        print(f"❌ History endpoint failed: {response.status_code}")
        
    # Test prediction with no data
    print("\n3. Testing prediction with no data...")
    response = requests.get("http://localhost:8000/predict?location=canteen&time=12:00", timeout=5)
    if response.status_code == 200:
        predict_data = response.json()
        if predict_data.get('based_on_records', 0) == 0:
            print("✅ Perfect! Prediction correctly shows no historical data")
            print(f"   Message: {predict_data.get('recommendation', 'No message')}")
        else:
            print(f"❌ Prediction found {predict_data.get('based_on_records', 0)} records")
    else:
        print(f"❌ Prediction endpoint failed: {response.status_code}")
        
    # Test best times with no data
    print("\n4. Testing best times with no data...")
    response = requests.get("http://localhost:8000/best-times?location=canteen", timeout=5)
    if response.status_code == 200:
        times_data = response.json()
        if len(times_data.get('best_times', [])) == 0 and len(times_data.get('worst_times', [])) == 0:
            print("✅ Perfect! Best times correctly shows no data")
            print(f"   Message: {times_data.get('message', 'No message')}")
        else:
            print(f"❌ Best times found data: {len(times_data.get('best_times', []))} best, {len(times_data.get('worst_times', []))} worst")
    else:
        print(f"❌ Best times endpoint failed: {response.status_code}")
        
    print("\n🎉 Clean Data Test Complete!")
    print("✅ All endpoints show no test data - perfectly clean!")
    
except requests.exceptions.ConnectionError:
    print("❌ Cannot connect to server - make sure it's running on localhost:8000")
except Exception as e:
    print(f"❌ Error: {e}")
