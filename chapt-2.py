# async/await, httpx, pytest

import asyncio, httpx

async def get_todo(client: httpx.AsyncClient, i: int) -> dict:
    r = await client.get(f"https://jsonplaceholder.typicode.com/todos/{i}")
    r.raise_for_status()
    return r.json()

async def main():
    async with httpx.AsyncClient(timeout=10) as client:
        todos = await asyncio.gather(*(get_todo(client, i) for i in range(1, 10)))
    for t in todos:
        print(t["id"], t["title"])

asyncio.run(main())