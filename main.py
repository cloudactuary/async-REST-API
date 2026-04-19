
import asyncio
import httpx
import polars as pl
import configs
import sys
import logging

logger = logging.getLogger(__name__)

logging.basicConfig(filename="app.log", level=logging.ERROR)
CONCURRENCY_LIMIT = 20
ERR_429_RETRY_DELAY = 180      # 3 minutes for 429 errors

def get_url(secret_data) -> str:
    return f"http://{secret_data['Server']['Address']}:{secret_data['Server']['Port']}/api/v1/logs"

async def fetch_page(client, secret_data, page_idx):
    try:
        resp = await client.get(get_url(secret_data = secret_data), params = {"page": page_idx})

        if resp.status_code == 429:
            print(f"Rate limited on page {page_idx}. Waiting {ERR_429_RETRY_DELAY}s...")
            await asyncio.sleep(ERR_429_RETRY_DELAY)
            return await fetch_page(client, page_idx)
        
        resp.raise_for_status()
        return resp.json()
    
    except Exception as e:
        logger.error(f"Failed process page: {page_idx}")
        logger.error(str(e))
        return None
    
async def main():
    secret_data = configs.read_secret_data()

    async with httpx.AsyncClient(timeout=30.0) as client:
        init_data = await fetch_page(client = client, secret_data = secret_data, page_idx = 1)

        if not init_data:
            print("Could not retrieve initial page. Exiting.")
            return None
        
        # calc total number of items and pages
        total_records = init_data.get("totalEntries", 0)
        records_per_page = len(init_data.get("items", []))
        total_pages = (total_records // records_per_page) + (total_records % records_per_page > 0)

        all_records = init_data.get("items", [])

        # fetch remain pages
        semaphore = asyncio.Semaphore(CONCURRENCY_LIMIT)

        async def sem_fetch(p):
            async with semaphore:
                return await fetch_page(client, secret_data, p)

        tasks = [sem_fetch(p) for p in range(2, total_pages + 1)]
        results = await asyncio.gather(*tasks)
    
        for res in results:
            if res and "items" in res:
                all_records.extend(res["items"])

        if all_records:
            return pl.DataFrame(all_records)
    return None
    
if __name__ == "__main__":
    df_result = asyncio.run(main())

    print(df_result.shape)

    if not df_result.is_empty():    
        if len(sys.argv) > 1:
            save_parquet_path = sys.argv[1]
        
        df_result.write_parquet(save_parquet_path)
