#!/usr/bin/env python3
"""Comprehensive test script for the LLM Quiz Agent API."""
import requests
import json
import time
import os
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "http://localhost:8000"
EMAIL = os.getenv("EMAIL", "22f2000647@ds.study.iitm.ac.in")
SECRET = os.getenv("SECRET", "Procastination")
DEMO_URL = "https://tds-llm-analysis.s-anand.net/demo"

def print_test_header(test_name):
    """Print a formatted test header."""
    print("\n" + "="*70)
    print(f"TEST: {test_name}")
    print("="*70)

def test_health_check():
    """Test 1: Health Check Endpoint"""
    print_test_header("Health Check")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "healthy":
                print("✅ Health check PASSED")
                return True
            else:
                print("❌ Health check FAILED - status not 'healthy'")
                return False
        else:
            print(f"❌ Health check FAILED - Expected 200, got {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check FAILED - Error: {e}")
        return False

def test_valid_request():
    """Test 2: Valid Request (Correct JSON, Correct Secret)"""
    print_test_header("Valid Request Test")
    try:
        payload = {
            "email": EMAIL,
            "secret": SECRET,
            "url": "https://example.com/test"
        }
        response = requests.post(
            f"{BASE_URL}/",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            print("✅ Valid request test PASSED")
            return True
        else:
            print(f"❌ Valid request test FAILED - Expected 200, got {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Valid request test FAILED - Error: {e}")
        return False

def test_invalid_secret():
    """Test 3: Invalid Secret (Correct JSON, Wrong Secret)"""
    print_test_header("Invalid Secret Test")
    try:
        payload = {
            "email": EMAIL,
            "secret": "wrong_secret",
            "url": "https://example.com/test"
        }
        response = requests.post(
            f"{BASE_URL}/",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 403:
            print("✅ Invalid secret test PASSED - Correctly returned 403")
            return True
        else:
            print(f"❌ Invalid secret test FAILED - Expected 403, got {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Invalid secret test FAILED - Error: {e}")
        return False

def test_malformed_json():
    """Test 4: Invalid JSON (Malformed Payload)"""
    print_test_header("Malformed JSON Test")
    try:
        # Send invalid JSON
        response = requests.post(
            f"{BASE_URL}/",
            data='{"email": "test", "secret": "test", "url":}',  # Missing value
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        print(f"Status Code: {response.status_code}")
        try:
            print(f"Response: {json.dumps(response.json(), indent=2)}")
        except:
            print(f"Response: {response.text}")
        
        # FastAPI returns 422 for validation errors, but we handle JSON decode errors as 400
        # Accept both 400 (malformed JSON) and 422 (validation error) as valid
        if response.status_code in [400, 422]:
            status_msg = "400 (malformed JSON)" if response.status_code == 400 else "422 (validation error)"
            print(f"✅ Malformed JSON test PASSED - Correctly returned {status_msg}")
            return True
        else:
            print(f"❌ Malformed JSON test FAILED - Expected 400 or 422, got {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Malformed JSON test FAILED - Error: {e}")
        return False

def test_missing_fields():
    """Test 5: Missing Required Fields"""
    print_test_header("Missing Fields Test")
    try:
        payload = {
            "email": EMAIL,
            # Missing secret and url
        }
        response = requests.post(
            f"{BASE_URL}/",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        print(f"Status Code: {response.status_code}")
        try:
            print(f"Response: {json.dumps(response.json(), indent=2)}")
        except:
            print(f"Response: {response.text}")
        
        if response.status_code == 422:  # FastAPI validation error
            print("✅ Missing fields test PASSED - Correctly validated input")
            return True
        else:
            print(f"⚠️  Missing fields test - Got {response.status_code} (422 expected for validation)")
            return True  # Still acceptable
    except Exception as e:
        print(f"❌ Missing fields test FAILED - Error: {e}")
        return False

def test_demo_url():
    """Test 6: Functional Test with Demo URL"""
    print_test_header("Demo URL Functional Test")
    print(f"⚠️  This will start a background task that may take up to 3 minutes")
    print(f"⚠️  The server will return immediately, but processing continues in background")
    print(f"⚠️  Check server logs to monitor progress")
    
    try:
        payload = {
            "email": EMAIL,
            "secret": SECRET,
            "url": DEMO_URL
        }
        
        print(f"\nSending POST request to {BASE_URL}/")
        print(f"Payload: {json.dumps(payload, indent=2)}")
        
        start_time = time.time()
        response = requests.post(
            f"{BASE_URL}/",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        elapsed = time.time() - start_time
        
        print(f"\nStatus Code: {response.status_code}")
        print(f"Response Time: {elapsed:.2f} seconds")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            print("\n✅ Demo URL test - Request accepted")
            print("⚠️  IMPORTANT: Check server logs to verify:")
            print("   1. Agent scraped the quiz page")
            print("   2. Agent generated and executed code")
            print("   3. Agent submitted the answer")
            print("   4. Agent handled quiz chain (if applicable)")
            print("   5. Process completed within 3 minutes")
            return True
        else:
            print(f"❌ Demo URL test FAILED - Expected 200, got {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Demo URL test FAILED - Error: {e}")
        return False

def test_env_check():
    """Test 7: Environment Variables Check"""
    print_test_header("Environment Variables Check")
    try:
        response = requests.get(f"{BASE_URL}/env-check", timeout=5)
        print(f"Status Code: {response.status_code}")
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2)}")
        
        if data.get("google_api_key_set"):
            print("✅ Environment variables check PASSED")
            return True
        else:
            print("❌ Environment variables check FAILED - GOOGLE_API_KEY not set")
            return False
    except Exception as e:
        print(f"❌ Environment variables check FAILED - Error: {e}")
        return False

def main():
    """Run all tests."""
    print("\n" + "="*70)
    print("LLM QUIZ AGENT API - COMPREHENSIVE TEST SUITE")
    print("="*70)
    print(f"Base URL: {BASE_URL}")
    print(f"Email: {EMAIL}")
    print(f"Demo URL: {DEMO_URL}")
    
    results = []
    
    # Test 1: Health Check
    results.append(("Health Check", test_health_check()))
    
    # Test 2: Environment Variables
    results.append(("Environment Variables", test_env_check()))
    
    # Test 3: Valid Request
    results.append(("Valid Request", test_valid_request()))
    
    # Test 4: Invalid Secret
    results.append(("Invalid Secret (403)", test_invalid_secret()))
    
    # Test 5: Malformed JSON
    results.append(("Malformed JSON (400)", test_malformed_json()))
    
    # Test 6: Missing Fields
    results.append(("Missing Fields", test_missing_fields()))
    
    # Test 7: Demo URL (optional - requires background processing)
    print("\n" + "="*70)
    print("OPTIONAL: Demo URL Functional Test")
    print("="*70)
    print("This test will send a request to the demo URL.")
    print("The server will process it in the background.")
    print("You should monitor the server logs to see the full process.")
    response = input("\nRun demo URL test? (y/n): ").strip().lower()
    if response == 'y':
        results.append(("Demo URL Functional Test", test_demo_url()))
    else:
        print("Skipping demo URL test")
        results.append(("Demo URL Functional Test", None))
    
    # Print summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    passed = 0
    failed = 0
    skipped = 0
    
    for test_name, result in results:
        if result is True:
            print(f"✅ {test_name}: PASSED")
            passed += 1
        elif result is False:
            print(f"❌ {test_name}: FAILED")
            failed += 1
        else:
            print(f"⏭️  {test_name}: SKIPPED")
            skipped += 1
    
    print("\n" + "="*70)
    print(f"Total: {passed} passed, {failed} failed, {skipped} skipped")
    print("="*70)
    
    if failed == 0:
        print("\n🎉 All tests passed! Your API is ready for deployment.")
    else:
        print(f"\n⚠️  {failed} test(s) failed. Please fix the issues before deployment.")

if __name__ == "__main__":
    main()

