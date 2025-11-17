import asyncio
import aiohttp
import json
import aiofiles

async def fetch_url(session: aiohttp.ClientSession, url: str, semaphore: asyncio.Semaphore):
    async with semaphore:
        try:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                return {"url": url, "status": response.status}
        except asyncio.TimeoutError:
            return {"url": url, "status": "timeout"}
        except aiohttp.ClientConnectorError:
            return {"url": url, "status": 0} 
        except aiohttp.ClientError as e:
            return {"url": url, "status": f"client_error: {str(e)}"}
        except Exception as e:
            return {"url": url, "status": f"error: {str(e)}"}

async def process_url_batch(session: aiohttp.ClientSession, urls_batch: list[str],
                            semaphore: asyncio.Semaphore, output_file: str):
    tasks=[fetch_url(session, url, semaphore) for url in urls_batch]
    results=await asyncio.gather(*tasks, return_exceptions=True)

    async with aiofiles.open(output_file, "a", encoding="utf-8") as f:
        for result in results:
            if isinstance(result, Exception):
                error_result={
                    "url" : "unknown",
                    "status": "error",
                    "error": f"task_exception: {str(result)}"
                }
                await f.write(json.dumps(error_result, ensure_ascii=False)+"\n")
            else:
                await f.write(json.dumps(result, ensure_ascii=False)+"\n")

async def fetch_urls(input_file: str, output_file:str, batch_size: int=100, max_concurrent: int=5):
    semaphore=asyncio.Semaphore(max_concurrent)

    async with aiofiles.open(output_file, "w", encoding="utf-8") as f:
        await f.write("")
    
    connector=aiohttp.TCPConnector(limit=0, limit_per_host=0)
    session_timeout=aiohttp.ClientTimeout(total=None, sock_connect=30, sock_read=300)

    async with aiohttp.ClientSession(
        connector=connector,
        timeout=session_timeout,
        headers={"User-Agent": "AsyncURLFetcher/1.0"}
    ) as session:
        
        async with aiofiles.open(input_file, "r", encoding="utf-8") as f:
            url_batch=[]
            async for line in f:
                url=line.strip()
                if url:
                    url_batch.append(url)

                    if len(url_batch)>=batch_size:
                        await process_url_batch(session, url_batch, semaphore, output_file)
                        url_batch=[]
                        print(f"Обработан батч из {batch_size} URL-ов")
            if url_batch:
                await process_url_batch(session, url_batch, semaphore, output_file)
                print(f"Обработан батч из {len(url_batch)} URL-ов")
            

if __name__ == '__main__':
    test_urls = [
        "https://example.com",
        "https://httpbin.org/status/404", 
        "https://nonexistent.url"
    ]

    with open('urls.txt', 'w', encoding='utf-8') as f:
        for url in test_urls:
            f.write(url + '\n')

    asyncio.run(fetch_urls('urls.txt', './results_2.jsonl'))
