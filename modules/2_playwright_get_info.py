import asyncio
from playwright.async_api import async_playwright
from asgiref.sync import sync_to_async
from load_django import *


@sync_to_async
def get_new_task():
    return Task.objects.filter(status="New").first()

@sync_to_async
def update_task_status(task, status, error=""):
    task.status = status
    if error:
        task.error_message = error
    task.save()

@sync_to_async
def save_phone_data(data):
    if data.get('price_regular'):
        data['price_regular'] = "".join(data['price_regular'].split())
    if data.get('price_promo'):
        data['price_promo'] = "".join(data['price_promo'].split())
        
    Phone.objects.update_or_create(product_code=data['product_code'], defaults=data)

async def scrape_product_details():
    task = await get_new_task()
    if not task:
        print("There are no new tasks.")
        return

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={'width': 700, 'height': 2080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        )
        page = await context.new_page()

        try:
            # Update the status to Processing
            await update_task_status(task, "Processing")
            print(f"Let's start parsing: {task.url}")
            
            await page.goto(task.url, wait_until="domcontentloaded", timeout=60000)
            await page.wait_for_timeout(3000)

           # --- 1. EXPANDING CHARACTERISTICS  ---
            try:
                
                expand_selectors = [
                    
                    "a[href='#br-characteristics']",
                    "a.scroll-to-element-after"
                ]
                for selector in expand_selectors:
                    if await page.is_visible(selector):
                        await page.click(selector, force=True)
                        print(f"✅ Features expanded through {selector}")
                        await page.wait_for_timeout(1000)
                        break
            except:
                print("Expand button not found.")

            # --- 2. DATA COLLECTION ---
            data = {}
            data['full_name'] = await page.inner_text("h1.main-title")
            
            # Price
            try:
                data['price_regular'] = await page.locator("//div[@class='price-wrapper']//span").first.inner_text()
            except:
                data['price_regular'] = None

            # Promotional price
            try:
                data['price_promo'] = await page.inner_text(".price-wrapper span.red-price")
            except:
                data['price_promo'] = None

            # Product code and reviews
            data['product_code'] = (await page.inner_text("span.br-pr-code-val")).strip()
            
            try:
                data['reviews_count'] = await page.inner_text("a.reviews-count span")
            except:
                data['reviews_count'] = "0"

            # --- 3. PHOTO ---
            img_locators = page.locator("//div[contains(@class, 'br-pr-main-block')]//div[contains(@class, 'slick-slide')]//img")
            photos = await img_locators.evaluate_all(
                "list => list.map(img => img.src).filter(src => src && !src.includes('base64'))"
            )
            data['photos'] = list(set(photos))

            # --- 4. CHARACTERISTICS ---
            print("I'm starting to collect characteristics...")
            
            # Scroll to the characteristics table to activate the download
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight);")
            await page.wait_for_timeout(1000)

            # --- 5. COLLECTION OF ALL CHARACTERISTICS ---
            specs = {}
            chr_items = await page.query_selector_all(".br-pr-chr-item")
            

            for item in chr_items:
                
                spans = await item.query_selector_all("span")
                
                for i in range(0, len(spans), 2):
                    if i + 1 < len(spans):
                        try:
                            # Отримуємо текст і чистимо його
                            raw_key = await spans[i].inner_text()
                            raw_val = await spans[i+1].inner_text()
                            
                            key = raw_key.replace(":", "").strip()
                            val = " ".join(raw_val.split())
                            
                            if key:
                                specs[key] = val
                        except Exception as e:
                            continue

            print(f"Successfully collected unique parameters: {len(specs)}")
            data['specifications'] = specs
            
           
            data['manufacturer'] = specs.get('Виробник') or specs.get('Бренд')
            data['color'] = specs.get('Колір') or specs.get('Color')
            data['memory_capacity'] = specs.get("Вбудована пам'ять") or specs.get("Об'єм пам'яті")
            data['screen_diagonal'] = specs.get('Діагональ екрану') or specs.get('Діагональ дисплея')
            data['display_resolution'] = specs.get('Роздільна здатність екрану')
            data['link'] = task.url

            
            await save_phone_data(data)
            await update_task_status(task, "Done")
            print(f"Data collected and stored: {data['full_name']}")

        except Exception as e:
            print(f"❌ Error: {e}")
            await update_task_status(task, "Error", str(e))
            await page.screenshot(path="/modules/error/worker_error.png")
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(scrape_product_details())