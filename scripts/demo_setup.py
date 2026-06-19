import subprocess
import time
import os

def run_cmd(cmd: str, wait=False):
    print(f"\n>>> Executing: {cmd}")
    if wait:
        result = subprocess.run(cmd, shell=True)
        if result.returncode != 0:
            print(f"FAILED: {cmd}")
            exit(1)
    else:
        subprocess.Popen(cmd, shell=True)

def setup_demo():
    print("==================================================")
    print("DELL COMPATIBILITY ENGINE - DEMO SETUP")
    print("==================================================")
    
    # 1. Start Infrastructure
    run_cmd("docker-compose up -d postgres neo4j redis qdrant", wait=True)
    
    print("Waiting for databases to initialize (15s)...")
    time.sleep(15)
    
    # 2. Start Backend & Frontend via Docker
    print("Starting App Containers...")
    run_cmd("docker-compose up -d backend frontend nginx", wait=True)
    
    print("Waiting for backend to be ready (10s)...")
    time.sleep(10)

    # 3. Setup Data inside the backend container
    run_cmd("docker-compose exec -T backend python scripts/seed_demo_data.py", wait=True)
    run_cmd("docker-compose exec -T backend python scripts/load_demo_graph.py", wait=True)
    run_cmd("docker-compose exec -T backend pip install reportlab", wait=True)
    run_cmd("docker-compose exec -T backend python scripts/generate_demo_documents.py", wait=True)
    
    # 4. Verify Health
    print("Verifying Health...")
    time.sleep(5)
    run_cmd("docker-compose exec -T backend python scripts/health_check.py", wait=True)
    
    print("\n==================================================")
    print("DEMO ENVIRONMENT READY")
    print("Frontend Access: http://localhost:80 (via Nginx)")
    print("API Access: http://localhost:8000/api/docs")
    print("==================================================")

if __name__ == "__main__":
    setup_demo()
