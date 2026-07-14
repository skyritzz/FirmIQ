import subprocess
import time
import requests
import threading
import sys

peak_mem = 0.0
running = True

def monitor_stats():
    global peak_mem, running
    while running:
        try:
            result = subprocess.run(
                ["docker", "stats", "--no-stream", "--format", "{{.MemUsage}}", "firmiq-api-1"],
                capture_output=True, text=True
            )
            mem_str = result.stdout.strip().split(" / ")[0]
            val = 0.0
            if mem_str.endswith("GiB"):
                val = float(mem_str[:-3]) * 1024
            elif mem_str.endswith("MiB"):
                val = float(mem_str[:-3])
            elif mem_str.endswith("GB"):
                val = float(mem_str[:-2]) * 1024
            elif mem_str.endswith("MB"):
                val = float(mem_str[:-2])
            elif mem_str.endswith("B") and not mem_str.endswith("iB") and not mem_str.endswith("MB"):
                val = float(mem_str[:-1]) / (1024*1024)
            
            if val > peak_mem:
                peak_mem = val
        except Exception as e:
            pass
        time.sleep(0.5)

t = threading.Thread(target=monitor_stats)
t.start()

print("Monitoring API container memory...")
time.sleep(2)  # Get baseline

print(f"Baseline memory: {peak_mem:.2f} MiB")

print("Sending QA query to trigger embedding & reranking...")
start_time = time.time()
try:
    resp = requests.post("http://localhost:8000/api/query", json={"query": "What did the court hold in Bachan Singh?"}, timeout=120)
    latency = time.time() - start_time
    print(f"Query finished with status: {resp.status_code} in {latency:.2f}s")
except Exception as e:
    print("Query error:", e)

time.sleep(2)
running = False
t.join()

print(f"Peak memory during query: {peak_mem:.2f} MiB")
