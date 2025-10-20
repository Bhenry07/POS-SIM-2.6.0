#!/usr/bin/env python3
"""
Quick test script for debug stats API
"""
import requests
import json

def test_debug_stats():
    try:
        url = "http://127.0.0.1:8090/api/debug/stats"
        print(f"Testing debug stats API: {url}")
        
        response = requests.get(url)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Success! Debug stats data:")
            print(json.dumps(data, indent=2))
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == "__main__":
    test_debug_stats()