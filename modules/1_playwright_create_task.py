import asyncio
import os
from playwright.async_api import async_playwright
from asgiref.sync import sync_to_async
from load_django import *

@sync_to_async
def save_task_to_db(url):
    """Saves the link to the database if it is not already there."""
    task, created = Task.objects.get_or_create(
        url=url, 
        defaults={'status': 'New'}
    )
    return created

async def create_task():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={'width': 700, 'height': 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        
        try:
            print("Opening the main page of Brain...")
            await page.goto("https://brain.com.ua/ukr/", wait_until="domcontentloaded", timeout=60000)

            # --- STEP 1: SEARCH FOR A PRODUCT --
            print("Looking for a search box...")
            
            search_selector = "input.qsr-input, input.quick-search-input, input[name='search']"
            
            try:
                search_input = page.locator(search_selector).first
                await search_input.wait_for(state="visible", timeout=15000)

                await search_input.click()

                await search_input.type("Apple iPhone 15 128GB Black", delay=100)
                print("✍️ Текст введено.")

                await page.keyboard.press("Enter")

                await page.wait_for_load_state("networkidle")
                print("The request has been sent, I am waiting for the results.")

            except Exception as e:
                await page.screenshot(path="/modules/error/search_interaction_error.png")
                print(f"Interaction error: {e}. Screenshot saved.")
                raise e

            # --- STEP 2: GETTING THE LINK (Universal Method) ---
            product_link_selector = ".br-pp-ipd-hidden a, a.br-pr-list-item-title, .br-pr-list-item a"
            
            print("Waiting for the product link...")
            await page.wait_for_selector(product_link_selector, state="visible", timeout=15000)
            
            first_product = page.locator(product_link_selector).first
            product_url = await first_product.get_attribute("href")

            # Check if the link is complete
            if product_url and product_url.startswith("/"):
                product_url = "https://brain.com.ua" + product_url

            if product_url:
                created = await save_task_to_db(product_url)
                if created:
                    print(f"Task successfully created: {product_url}")
                else:
                    print(f"This link is already in the queue (Task).")
            else:
                print("Failed to extract href attribute.")

        except Exception as e:
            print(f"Error: {e}")
            await page.screenshot(path="/modules/error/create_task_debug.png")
            print("Screenshot of the error saved: create_task_debug.png")
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(create_task())