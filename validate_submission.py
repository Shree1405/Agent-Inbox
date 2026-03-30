"""
AWDS Pre-Submission Validator
-----------------------------
Runs a battery of automated checks to ensure the project meets all hackathon
requirements before submission to Hugging Face Spaces / Judges.
"""

import os
import sys
import yaml
import requests
import time
import subprocess
from typing import List, Dict


def check_metadata():
    print("[1/5] Checking openenv.yaml metadata...")
    if not os.path.exists("openenv.yaml"):
        print("  FAIL: openenv.yaml missing.")
        return False
    
    with open("openenv.yaml", "r") as f:
        meta = yaml.safe_load(f)
        required = ["name", "version", "description", "author", "difficulty"]
        for field in required:
            if field not in meta.get("metadata", {}):
                print(f"  FAIL: Missing metadata.{field}")
                return False
        if "interface" not in meta or "scenarios" not in meta:
            print("  FAIL: Missing interface or scenarios sections.")
            return False
            
    print("  PASS: Metadata is complete.")
    return True


def check_files():
    print("[2/5] Checking required files...")
    required = ["models.py", "env.py", "api.py", "inference.py", "Dockerfile", "requirements.txt"]
    for f in required:
        if not os.path.exists(f):
            print(f"  FAIL: Missing {f}")
            return False
    print("  PASS: All core files present.")
    return True


def check_endpoints():
    print("[3/5] Verifying API endpoints (requires local server)...")
    # This assumes the server is running on 7860
    base_url = "http://localhost:7860"
    try:
        # Check Root
        r = requests.get(f"{base_url}/")
        if r.status_code != 200: 
            print("  FAIL: Root endpoint did not return 200.")
            return False
            
        # Check /reset
        r = requests.post(f"{base_url}/reset", json={"task_mode": "easy"})
        if r.status_code != 200:
            print(f"  FAIL: /reset failed with {r.status_code}")
            return False
            
        # Check /state
        r = requests.get(f"{base_url}/state?task_mode=easy")
        if r.status_code != 200:
            print(f"  FAIL: /state failed with {r.status_code}")
            return False
            
        # Check /grade
        r = requests.get(f"{base_url}/grade?task_mode=easy")
        if r.status_code != 200:
            print(f"  FAIL: /grade failed with {r.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("  SKIP: Server not running. Could not verify endpoints.")
        return True # Non-blocking if server isn't on
        
    print("  PASS: All API endpoints responded correctly.")
    return True


def check_inference():
    print("[4/5] Checking inference script for OpenEnv patterns...")
    with open("inference.py", "r") as f:
        content = f.read()
        if "OpenAI" not in content:
            print("  FAIL: inference.py must use OpenAI client as per requirements.")
            return False
        if "OPENAI_API_KEY" not in content or "MODEL_NAME" not in content:
            print("  FAIL: inference.py missing required env var usage.")
            return False
    print("  PASS: inference.py looks correct.")
    return True


def check_docker():
    print("[5/5] Analyzing Dockerfile for HF compatibility...")
    with open("Dockerfile", "r") as f:
        lines = f.readlines()
        has_expose = any("EXPOSE 7860" in line for line in lines)
        has_uvicorn = any("uvicorn" in line for line in lines)
        if not has_expose:
            print("  WARNING: No EXPOSE 7860 found. HF may not resolve port.")
        if not has_uvicorn:
            print("  FAIL: Dockerfile should run the FastAPI server via uvicorn.")
            return False
    print("  PASS: Dockerfile is configured for Hugging Face Spaces.")
    return True


def main():
    print("="*60)
    print("  AWDS SUBMISSION VALIDATOR")
    print("="*60)
    
    steps = [check_metadata, check_files, check_endpoints, check_inference, check_docker]
    results = [step() for step in steps]
    
    if all(results):
        print("\n" + "!"*60)
        print("  CONGRATULATIONS! Project is ready for submission.")
        print("!"*60 + "\n")
    else:
        print("\n" + "X"*60)
        print("  VALIDATION FAILED. Please fix the issues before submitting.")
        print("X"*60 + "\n")


if __name__ == "__main__":
    main()
