#!/usr/bin/env python3
"""Test script to verify .env file loading."""
import os
from dotenv import load_dotenv

print("Current working directory:", os.getcwd())
print("\nTrying to load .env file...")

# Try loading
result = load_dotenv('.env', override=True)
print(f"load_dotenv result: {result}")

# Check if file exists
env_path = os.path.join(os.getcwd(), '.env')
print(f".env file exists: {os.path.exists(env_path)}")
print(f".env file path: {env_path}")

# Check environment variables
print("\nEnvironment variables:")
print(f"GOOGLE_API_KEY set: {bool(os.getenv('GOOGLE_API_KEY'))}")
print(f"GOOGLE_API_KEY length: {len(os.getenv('GOOGLE_API_KEY', ''))}")
print(f"EMAIL set: {bool(os.getenv('EMAIL'))}")
print(f"SECRET set: {bool(os.getenv('SECRET'))}")

# Try reading file directly
if os.path.exists(env_path):
    print("\nReading .env file directly:")
    with open(env_path, 'r') as f:
        content = f.read()
        print(content)
        print(f"\nFile has {len(content)} characters")


