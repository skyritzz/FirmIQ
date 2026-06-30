#!/usr/bin/env python3
"""FirmIQ Health Check — Verify all services are running."""

import sys
import os

try:
    import httpx
except ImportError:
    os.system(f"{sys.executable} -m pip install httpx")
    import httpx


SERVICES = {
    "API": os.getenv("API_URL", "http://localhost:8000") + "/api/health",
    "Qdrant": os.getenv("QDRANT_URL", "http://localhost:6333") + "/healthz",
    "Ollama": os.getenv("OLLAMA_URL", "http://localhost:11434") + "/api/tags",
    "Redis": None,  # No HTTP endpoint, checked via API
}


def check_service(name: str, url: str) -> bool:
    """Check if a service is healthy."""
    try:
        response = httpx.get(url, timeout=10.0)
        if response.status_code < 400:
            print(f"  ✅ {name}: healthy ({url})")
            return True
        else:
            print(f"  ❌ {name}: unhealthy (status {response.status_code})")
            return False
    except Exception as e:
        print(f"  ❌ {name}: unreachable ({e})")
        return False


def main():
    print("=" * 50)
    print("🏥 FirmIQ Health Check")
    print("=" * 50)
    print()

    all_healthy = True

    for name, url in SERVICES.items():
        if url is None:
            print(f"  ⏭️  {name}: skipped (no HTTP endpoint)")
            continue
        if not check_service(name, url):
            all_healthy = False

    # Check if Ollama has llama3.1 model
    try:
        response = httpx.get(
            os.getenv("OLLAMA_URL", "http://localhost:11434") + "/api/tags",
            timeout=10.0,
        )
        models = response.json().get("models", [])
        model_names = [m.get("name", "") for m in models]
        has_llama = any("llama3.1" in name for name in model_names)
        if has_llama:
            print(f"  ✅ Ollama Model: llama3.1 available")
        else:
            print(f"  ⚠️  Ollama Model: llama3.1 not found. Available: {model_names}")
            print(f"      Run: docker-compose exec ollama ollama pull llama3.1:8b-instruct-q4_0")
    except Exception:
        pass

    # Check frontend
    try:
        response = httpx.get("http://localhost:3001", timeout=10.0)
        if response.status_code < 400:
            print(f"  ✅ Frontend: serving on http://localhost:3001")
        else:
            print(f"  ❌ Frontend: status {response.status_code}")
            all_healthy = False
    except Exception as e:
        print(f"  ❌ Frontend: not reachable ({e})")
        all_healthy = False

    print()
    if all_healthy:
        print("🎉 All services are healthy!")
    else:
        print("⚠️  Some services are not healthy. Check Docker Compose logs.")
        sys.exit(1)


if __name__ == "__main__":
    main()
