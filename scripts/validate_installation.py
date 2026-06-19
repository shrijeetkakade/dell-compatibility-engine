import os
import subprocess
import sys

def run_cmd(cmd: str):
    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"ERROR executing '{cmd}': {result.stderr}")
        return False
    return True

def validate():
    print("Validating Environment & Dependencies...")
    
    # 1. Environment variables
    env_file = os.path.join(os.path.dirname(__file__), '../backend/.env')
    if not os.path.exists(env_file):
        print("[WARNING] backend/.env is missing. Demo might fail if OPENAI_API_KEY is not set.")
        
    # 2. Check docker-compose
    print("Checking Docker services...")
    if not run_cmd("docker-compose ps"):
        print("[ERROR] docker-compose not running or invalid.")
        
    # 3. Check Python syntax / imports
    print("Checking Backend Imports...")
    if not run_cmd("python -m compileall backend/app"):
        print("[ERROR] Syntax errors found in backend.")

    print("\nValidation Complete. Ready for Demo Setup.")

if __name__ == "__main__":
    validate()
