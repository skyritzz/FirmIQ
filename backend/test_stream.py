import httpx
import asyncio

async def main():
    async with httpx.AsyncClient() as client:
        try:
            async with client.stream(
                "POST", 
                "http://127.0.0.1:8000/api/query", 
                json={"query": "Compare penalty clauses", "filters": {}},
                timeout=300.0
            ) as response:
                print(f"Status: {response.status_code}")
                async for chunk in response.aiter_text():
                    print(f"CHUNK: {repr(chunk)}")
        except Exception as e:
            print(f"ERROR: {repr(e)}")

if __name__ == "__main__":
    asyncio.run(main())
