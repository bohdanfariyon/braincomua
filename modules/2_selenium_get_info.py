import os
import sys
import django
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from load_django import *
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

def scrape_task():
    task = Task.objects.filter(status="New").first()
    if not task:
        print("No new tasks.")
        return

    options = webdriver.ChromeOptions()
    options.add_argument("--headless") 
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=700,1080")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    try:
        task.status = "Processing"
        task.save()
        
        driver.get(task.url)
        time.sleep(5)

        # Click the "Show all characteristics" button, if it exists
        try:
            more_btn = driver.find_element(By.XPATH, "//button[contains(@class, 'br-prs-button')]")
            driver.execute_script("arguments[0].click();", more_btn)
            time.sleep(1)
        except:
            pass

        data = {}
        data['full_name'] = driver.find_element(By.XPATH, "//h1[@class='main-title']").text
        
        # Price
        try:
            data['price_regular'] = driver.find_element(By.XPATH, "//div[@class='price-wrapper']//span").text
        except:
            data['price_regular'] = None

        try:
            data['price_promo'] = driver.find_element(By.CSS_SELECTOR, ".price-wrapper span.red-price").text

        except:
            data['price_promo'] = None

        # Product code and reviews count
        data['product_code'] = driver.find_element(By.XPATH, "//span[@class='br-pr-code-val']").get_attribute("innerText").strip()
        data['reviews_count'] = driver.find_element(By.XPATH, "//a[contains(@class, 'reviews-count')]//span").get_attribute("innerText")

        # Photos
        images = driver.find_elements(By.XPATH, "//div[contains(@class, 'br-pr-main-block')]//div[contains(@class, 'slick-slide')]//img")
        data['photos'] = list(set([img.get_attribute("src") for img in images if img.get_attribute("src")]))

        try:
            char_link = driver.find_element(By.XPATH, "//a[@href='#br-characteristics']")
            
            driver.execute_script("arguments[0].click();", char_link)
            
            print("Features are expanded via JS-click.")
            time.sleep(2) 
        except Exception as e:
            print(f"❌ Error: {e}")

        # Characteristics 
        specs = {}
        chr_items = driver.find_elements(By.XPATH, "//div[@class='br-pr-chr-item']")
        for item in chr_items:
            spans = item.find_elements(By.TAG_NAME, "span")
            for i in range(0, len(spans), 2):
                if i+1 < len(spans):
                    key = spans[i].text.strip().replace(":", "")
                    val = " ".join(spans[i+1].text.split())
                    if key: specs[key] = val
        
        data['specifications'] = specs
        
       
        data['manufacturer'] = specs.get('Виробник')
        data['color'] = specs.get('Колір')
        data['memory_capacity'] = specs.get("Вбудована пам'ять")
        data['screen_diagonal'] = specs.get('Діагональ екрану')
        data['display_resolution'] = specs.get('Роздільна здатність екрану')
        data['link'] = task.url

        print(f"Data collected: {data}")

        Phone.objects.create(**data)
        task.status = "Done"
        
    except Exception as e:
        print(f"Error: {e}")
        task.status = "Error"
        task.error_message = str(e)
    
    finally:
        task.save()
        driver.quit()

if __name__ == "__main__":
    scrape_task()