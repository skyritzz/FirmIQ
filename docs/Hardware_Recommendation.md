# Hardware Recommendation for Pilot

**Decision: Provide a Loaner Server (or High-End Loaner Laptop)**

## Rationale

When pitching an on-premise, localized AI solution to a law firm, the **first impression is everything**. Since FirmIQ runs the Llama 3.1 8B model locally, along with a Qdrant vector database and Redis/Celery workers, the hardware requirements are significant. 

### Why a Loaner Device is the Best Approach:
1. **Guaranteed Performance:** Running local LLMs on a standard office laptop (e.g., 8GB/16GB RAM Intel machines) will result in extremely slow token generation (streaming) speeds, high CPU temperatures, and loud fan noise. This will make the software look "slow and heavy."
2. **Zero IT Friction:** Law firm IT departments are notoriously strict. Asking them to install Docker, pull multi-gigabyte models, and configure environments on their own machines for a 3-day pilot will cause massive delays and pushback. 
3. **The "Appliance" Experience:** By providing a pre-configured loaner device (a "black box"), you sell the experience of FirmIQ as a seamless, plug-and-play appliance. 

## Recommended Specifications
If you bring a loaner device, it should ideally be:
- **Apple Silicon (Mac):** M2 Max or M3 Max MacBook Pro / Mac Studio with at least **32GB of Unified Memory (RAM)**. Apple's unified memory architecture is currently the best consumer-grade hardware for running local LLMs smoothly.
- **Alternative (PC):** A dedicated machine with an NVIDIA RTX 3090 or 4090 GPU (24GB VRAM) and 32GB system RAM.

## The Pitch to the Firm
*“For this pilot, to ensure you get the fastest and most secure experience without requiring any work from your IT team, we are providing a dedicated, pre-configured 'FirmIQ Node' (the loaner device). You simply plug it into your network, and your lawyers can access the platform securely from their own browsers by navigating to the Node's local IP address. Zero installation required on their end, and the data never leaves the Node.”*
