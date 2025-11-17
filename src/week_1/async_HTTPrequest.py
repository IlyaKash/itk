import asyncio
import aiohttp
import json

urls = [
    "https://example.com",
    "https://httpbin.org/status/404",
    "https://nonexistent.url"
]

async def fetch_url(session: aiohttp.ClientSession, url: str, semaphore: asyncio.Semaphore):
    async with semaphore:
        try:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                return url, response.status
        except asyncio.TimeoutError:
            return url, "timeout"
        except aiohttp.ClientConnectorError:
            return url, 0
        except aiohttp.ClientError as e:
            return url, f"client_error: {str(e)}"
        except Exception as e:
            return url, f"error: {str(e)}"

async def fetch_urls(urls: list[str], file_path: str):
    semaphore=asyncio.Semaphore(5)
    results={}
    
    async with aiohttp.ClientSession() as session:
        tasks=[fetch_url(session, url, semaphore) for url in urls]
        completed_tasks=await asyncio.gather(*tasks)

        for url, status in completed_tasks:
            results[url]=status
        
        with open(file_path, "w", encoding="utf-8") as f:
            for url, status in results.items():
                record={
                    "url": url,
                    "status": status
                }
                f.write(json.dumps(record, ensure_ascii=False)+ "\n")
    return results
            

if __name__ == '__main__':
    asyncio.run(fetch_urls(urls, './results.jsonl'))
