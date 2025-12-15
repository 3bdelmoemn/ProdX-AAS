from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from crewai import Crew, Process
from controllers import create_llm
from agents import (
    create_queries_generator_agent,
    create_search_engine_agent,
    create_scraper_agent,
    create_report_generator_agent
)
from models.schemas import RequestAPI
from helpers import get_settings
import logging
from crewai.tools import tool
from tavily import TavilyClient
import json
from pathlib import Path
from uuid import uuid4
import asyncio
import re
from datetime import datetime, timedelta
import signal
import sys
import requests
from bs4 import BeautifulSoup

logger = logging.getLogger('uvicorn.error')
settings = get_settings()

output_dir = Path("assets/results")
output_dir.mkdir(parents=True, exist_ok=True)

app = FastAPI()

def handle_shutdown(signum, frame):
    logger.info(f"Received signal {signum}, initiating graceful shutdown...")
    sys.exit(0)

signal.signal(signal.SIGINT, handle_shutdown)
signal.signal(signal.SIGTERM, handle_shutdown)

def sanitize_filename(name: str) -> str:
    safe_name = re.sub(r'[^\w\s-]', '', name)
    safe_name = re.sub(r'[-\s]+', '_', safe_name)
    return safe_name.strip('_')[:100]

async def cleanup_old_files(hours: int = 24):
    try:
        cutoff = datetime.now() - timedelta(hours=hours)
        for file in output_dir.glob("*.html"):
            if datetime.fromtimestamp(file.stat().st_mtime) < cutoff:
                file.unlink()
                logger.info(f"Deleted old file: {file.name}")
    except Exception as e:
        logger.error(f"Cleanup failed: {e}")

@app.post("/ProdX_AAS/app")
async def launch(request_api: RequestAPI, background_tasks: BackgroundTasks):
    if not request_api.Product_Name or not request_api.Product_Name.strip():
        raise HTTPException(
            status_code=400,
            detail="Product name cannot be empty"
        )
    
    if request_api.Top_Number_Recommended < 1:
        raise HTTPException(
            status_code=400,
            detail="Top_Number_Recommended must be at least 1"
        )
    
    safe_name = sanitize_filename(request_api.Product_Name)
    if not safe_name:
        safe_name = "product"
    
    unique_id = uuid4().hex[:8]
    output_file = output_dir / f"{safe_name}_{unique_id}.html"
    
    logger.info(f"Starting research for: {request_api.Product_Name} (ID: {unique_id})")
    
    scraper_failed = {"insufficient_credits": False, "fail_count": 0}
    
    try:
        normal_llm = create_llm(
            model=settings.OPENAI_MODEL_ID_NORMAL,
            api_key=request_api.OpernRouter_API_Key,
            base_url=settings.OPENAI_BASE_URL,
        )

        search_llm = create_llm(
            model=settings.OPENAI_MODEL_ID_SEARCH,
            api_key=request_api.OpernRouter_API_Key,
            base_url=settings.OPENAI_BASE_URL
        )

        @tool
        def search_query_tool(query: str) -> str:
            """Search the web using Tavily API"""
            try:
                client = TavilyClient(api_key=request_api.Search_API_Key)
                results = client.search(
                    query=query,
                    num_results=settings.MAX_NUMBER_OF_PAGES_TO_SEARCH
                )
                return results
            except Exception as e:
                error_msg = str(e)
                logger.error(f"Search failed for query '{query}': {error_msg}")
                
                if "402" in error_msg or "credits" in error_msg.lower():
                    return json.dumps({
                        "error": "insufficient_credits",
                        "message": "Search API credits exhausted"
                    })
                else:
                    return json.dumps({
                        "error": "search_failed",
                        "message": error_msg
                    })

        @tool
        def scraper_tool(url: str) -> str:
            """Scrape product information from URL using BeautifulSoup"""
            if scraper_failed["insufficient_credits"]:
                return json.dumps({
                    "error": "max_attempts_reached",
                    "message": "Too many failed scraping attempts (skipped)",
                    "url": url
                })
            
            non_product_keywords = ['/news/', '/article/', '/blog/', '/review/', 
                                   '/guide/', '/sales-events/', '/compare/']
            if any(keyword in url.lower() for keyword in non_product_keywords):
                logger.info(f"Skipping non-product URL: {url}")
                return json.dumps({
                    "error": "non_product_page",
                    "message": "URL appears to be a news/article page, not a product page",
                    "url": url
                })
            
            try:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                    'Accept-Language': 'en-US,en;q=0.5',
                    'Accept-Encoding': 'gzip, deflate',
                    'Connection': 'keep-alive',
                    'Upgrade-Insecure-Requests': '1',
                    'Referer': 'https://www.google.com/',
                    'DNT': '1',
                    'Sec-Fetch-Dest': 'document',
                    'Sec-Fetch-Mode': 'navigate',
                    'Sec-Fetch-Site': 'none'
                }
                
                session = requests.Session()
                session.headers.update(headers)
                
                response = session.get(url, timeout=15, allow_redirects=True)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.content, 'html.parser')
                
                product_title = None
                title_selectors = [
                    'h1[class*="product"]',
                    'h1[class*="title"]',
                    '.product-title',
                    '.product-name',
                    '[itemprop="name"]',
                    'meta[property="og:title"]',
                    'meta[name="twitter:title"]',
                    'title',
                    'h1'
                ]
                for selector in title_selectors:
                    if 'meta' in selector or selector == 'title':
                        elem = soup.select_one(selector)
                        if elem:
                            if selector == 'title':
                                product_title = elem.get_text(strip=True)
                            else:
                                product_title = elem.get('content', '')
                            if product_title:
                                break
                    else:
                        title = soup.select_one(selector)
                        if title:
                            product_title = title.get_text(strip=True)
                            break
                
                product_current_price = None
                product_original_price = None
                currency = None
                
                price_selectors = [
                    '[itemprop="price"]',
                    '.price',
                    '.product-price',
                    '[class*="price"]',
                    'span[class*="Price"]',
                    'div[class*="price"]'
                ]
                
                for selector in price_selectors:
                    price_elem = soup.select_one(selector)
                    if price_elem:
                        price_text = price_elem.get_text(strip=True)
                        
                        prices = re.findall(r'[\d,]+\.?\d*', price_text)
                        if prices:
                            if len(prices) >= 2:
                                product_original_price = float(prices[0].replace(',', ''))
                                product_current_price = float(prices[1].replace(',', ''))
                            else:
                                product_current_price = float(prices[0].replace(',', ''))
                            
                            currency_match = re.search(r'([A-Z]{3}|[$€£¥₹]|EGP|SAR|AED)', price_text, re.IGNORECASE)
                            if currency_match:
                                currency = currency_match.group(1).upper()
                        break
                
                sale_price_elem = soup.select_one('[class*="sale"], [class*="discount"], [class*="special"]')
                if sale_price_elem and not product_original_price:
                    sale_text = sale_price_elem.get_text(strip=True)
                    prices = re.findall(r'[\d,]+\.?\d*', sale_text)
                    if len(prices) >= 2:
                        product_original_price = float(prices[0].replace(',', ''))
                        product_current_price = float(prices[1].replace(',', ''))
                
                product_image_url = None
                img_selectors = [
                    'img[itemprop="image"]',
                    '.product-image img',
                    '[class*="product"] img',
                    'img[class*="main"]',
                    'meta[property="og:image"]'
                ]
                for selector in img_selectors:
                    if 'meta' in selector:
                        img = soup.select_one(selector)
                        if img and img.get('content'):
                            product_image_url = img.get('content')
                            break
                    else:
                        img = soup.select_one(selector)
                        if img and img.get('src'):
                            img_url = img.get('src')
                            if img_url.startswith('//'):
                                img_url = 'https:' + img_url
                            elif img_url.startswith('/'):
                                from urllib.parse import urlparse
                                parsed = urlparse(url)
                                img_url = f"{parsed.scheme}://{parsed.netloc}{img_url}"
                            product_image_url = img_url
                            break
                
                product_specs = []
                spec_tables = soup.select('table[class*="spec"], .specifications table, [class*="specification"]')
                for table in spec_tables[:1]:
                    rows = table.find_all('tr')
                    for row in rows[:10]:
                        cells = row.find_all(['th', 'td'])
                        if len(cells) >= 2:
                            spec_name = cells[0].get_text(strip=True)
                            spec_value = cells[1].get_text(strip=True)
                            if spec_name and spec_value:
                                product_specs.append({
                                    "spec_name": spec_name,
                                    "spec_value": spec_value
                                })
                
                if not product_specs:
                    spec_lists = soup.select('ul[class*="spec"], .specifications ul, [class*="feature"]')
                    for spec_list in spec_lists[:1]:
                        items = spec_list.find_all('li')
                        for item in items[:10]:
                            text = item.get_text(strip=True)
                            if ':' in text:
                                parts = text.split(':', 1)
                                product_specs.append({
                                    "spec_name": parts[0].strip(),
                                    "spec_value": parts[1].strip()
                                })
                            elif text:
                                product_specs.append({
                                    "spec_name": "Feature",
                                    "spec_value": text
                                })
                
                product_discount_percentage = None
                if product_current_price and product_original_price and product_original_price > product_current_price:
                    product_discount_percentage = round(
                        ((product_original_price - product_current_price) / product_original_price) * 100, 
                        2
                    )
                
                product_data = {
                    "page_url": url,
                    "product_title": product_title,
                    "product_current_price": product_current_price,
                    "product_url": url,
                    "product_image_url": product_image_url,
                    "product_original_price": product_original_price,
                    "product_discount_percentage": product_discount_percentage,
                    "product_specs": product_specs,
                    "agent_recommendation_rank": None,
                    "agent_recommendation_notes": []
                }
                
                scraper_failed["fail_count"] = 0
                logger.info(f"Successfully scraped: {url} - {product_title or 'N/A'}")
                
                return json.dumps(product_data, ensure_ascii=False)
                
            except requests.exceptions.Timeout:
                logger.warning(f"Timeout scraping URL '{url}'")
                return json.dumps({
                    "error": "timeout",
                    "message": "Request timed out",
                    "url": url
                })
            except requests.exceptions.HTTPError as e:
                logger.warning(f"HTTP error for URL '{url}': {e}")
                return json.dumps({
                    "error": "http_error",
                    "message": f"HTTP {response.status_code}",
                    "url": url
                })
            except Exception as e:
                scraper_failed["fail_count"] += 1
                if scraper_failed["fail_count"] >= 5:
                    scraper_failed["insufficient_credits"] = True
                    logger.error(f"Too many scraping failures. Stopping scraper.")
                else:
                    logger.warning(f"Scraping failed for URL '{url}': {str(e)}")
                
                return json.dumps({
                    "error": "scraping_failed",
                    "message": str(e),
                    "url": url
                })

        queries_agent, queries_task = create_queries_generator_agent(
            llm=normal_llm,
            product_name=request_api.Product_Name,
            websites_list=request_api.Online_Stores,
            country_name=request_api.Country_Name,
            language=request_api.Language,
            verbose=False,
            output_path=None,
            tools=None
        )

        search_agent, search_task = create_search_engine_agent(
            llm=search_llm,
            verbose=False,
            output_path=None,
            tools=[search_query_tool]
        )

        scraper_agent, scraper_task = create_scraper_agent(
            llm=normal_llm,
            top_recommendations_no=request_api.Top_Number_Recommended,
            verbose=False,
            output_path=None,
            tools=[scraper_tool]
        )

        report_agent, report_task = create_report_generator_agent(
            llm=normal_llm,
            verbose=False,
            output_path=str(output_file)
        )

        crew = Crew(
            agents=[queries_agent, search_agent, scraper_agent, report_agent],
            tasks=[queries_task, search_task, scraper_task, report_task],
            process=Process.sequential,
            memory=False,
            verbose=False
        )

        logger.info("Starting crew execution...")
        
        try:
            await asyncio.wait_for(
                asyncio.to_thread(crew.kickoff),
                timeout=300.0
            )
        except asyncio.TimeoutError:
            logger.error("Crew execution timed out after 5 minutes")
            raise HTTPException(
                status_code=504,
                detail="Request timed out. The operation took too long to complete."
            )
        except asyncio.CancelledError:
            logger.warning("Crew execution was cancelled")
            raise
        
        logger.info("Crew execution completed")
        
        if not output_file.exists():
            logger.error(f"Output file not created: {output_file}")
            raise HTTPException(
                status_code=500,
                detail="HTML report was not generated. Check logs for details."
            )
        
        file_size = output_file.stat().st_size
        if file_size == 0:
            logger.error(f"Output file is empty: {output_file}")
            output_file.unlink()
            raise HTTPException(
                status_code=500,
                detail="HTML report is empty. Generation failed."
            )
        
        logger.info(f"Report generated successfully: {output_file.name} ({file_size} bytes)")
        
        background_tasks.add_task(
            lambda: output_file.unlink(missing_ok=True)
        )
        
        background_tasks.add_task(cleanup_old_files, hours=24)
        
        return FileResponse(
            path=str(output_file),
            media_type="text/html",
            filename=f"{safe_name}.html",
            status_code=200
        )

    except HTTPException:
        if output_file.exists():
            output_file.unlink(missing_ok=True)
        raise
    
    except Exception as e:
        logger.exception(f"ProdX_AAS failed for product '{request_api.Product_Name}'")
        
        if output_file.exists():
            try:
                output_file.unlink()
                logger.info(f"Cleaned up partial file: {output_file}")
            except Exception as cleanup_error:
                logger.error(f"Failed to cleanup file: {cleanup_error}")
        
        error_detail = str(e)
        if "API key" in error_detail.lower():
            error_detail = "Invalid API key provided. Please check your credentials."
        elif "rate limit" in error_detail.lower():
            error_detail = "API rate limit exceeded. Please try again later."
        
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate report: {error_detail}"
        )

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "ProdX_AAS",
        "output_dir": str(output_dir),
        "output_dir_exists": output_dir.exists()
    }

@app.on_event("startup")
async def startup_event():
    logger.info("Starting ProdX_AAS service...")
    logger.info(f"Output directory: {output_dir.absolute()}")
    await cleanup_old_files(hours=24)
    logger.info("ProdX_AAS service ready!")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down ProdX_AAS service...")
    
    try:
        tasks = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
        for task in tasks:
            task.cancel()
        
        await asyncio.gather(*tasks, return_exceptions=True)
        logger.info("All tasks cancelled successfully")
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")