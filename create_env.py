#!/usr/bin/env python3
"""Script to create .env file."""
import os

env_content = """EMAIL=22f2000647@ds.study.iitm.ac.in
SECRET=Procastination
GOOGLE_API_KEY=AIzaSyC_9tFdCYtzU_7cuJGVeuLC9coCixcBXJM
"""

env_path = os.path.join(os.getcwd(), '.env')
with open(env_path, 'w') as f:
    f.write(env_content)

print(f"Created .env file at: {env_path}")
print(f"File exists: {os.path.exists(env_path)}")
print(f"\nFile contents:")
with open(env_path, 'r') as f:
    print(f.read())

# Test loading
from dotenv import load_dotenv
load_dotenv(env_path)
print(f"\nEnvironment variables loaded:")
print(f"GOOGLE_API_KEY: {'SET' if os.getenv('GOOGLE_API_KEY') else 'NOT SET'}")
print(f"EMAIL: {'SET' if os.getenv('EMAIL') else 'NOT SET'}")
print(f"SECRET: {'SET' if os.getenv('SECRET') else 'NOT SET'}")


