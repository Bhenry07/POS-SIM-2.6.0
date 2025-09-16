#!/usr/bin/env python3
"""Test script to verify terminal saving functionality"""

import requests
import json

def test_terminal_save():
    base_url = "http://localhost:8000"
    
    # Test data
    test_terminals = [
        {
            "terminal_id": "TEST01",
            "site_id": "1", 
            "operator": "123",
            "operator_name": "Test User"
        },
        {
            "terminal_id": "TEST02",
            "site_id": "2",
            "operator": "456", 
            "operator_name": "Another User"
        }
    ]
    
    print("Testing terminal save functionality...")
    
    # 1. Get current terminals
    print("\n1. Getting current terminals...")
    response = requests.get(f"{base_url}/api/config/terminals")
    print(f"Status: {response.status_code}")
    current_terminals = response.json()
    print(f"Current terminals: {json.dumps(current_terminals, indent=2)}")
    
    # 2. Save new terminals
    print("\n2. Saving test terminals...")
    response = requests.put(
        f"{base_url}/api/config/terminals",
        headers={"Content-Type": "application/json"},
        json=test_terminals
    )
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Save result: {json.dumps(result, indent=2)}")
    else:
        print(f"Error: {response.text}")
        return False
    
    # 3. Verify terminals were saved
    print("\n3. Verifying saved terminals...")
    response = requests.get(f"{base_url}/api/config/terminals")
    print(f"Status: {response.status_code}")
    saved_terminals = response.json()
    print(f"Saved terminals: {json.dumps(saved_terminals, indent=2)}")
    
    # 4. Check if they match
    if len(saved_terminals) == len(test_terminals):
        print("\n✅ SUCCESS: Terminal saving is working!")
        return True
    else:
        print("\n❌ FAILURE: Terminal count doesn't match")
        return False

if __name__ == "__main__":
    test_terminal_save()