import os
import sys
import django
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from load_django import *

def create_search_task():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless") 
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=700,1080")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    wait = WebDriverWait(driver, 15) 
    
    try:
        print("Opening the site...")
        driver.get("https://brain.com.ua/ukr/")
        
        

        print("Looking for a search box...")

        search_xpath = "//input[@name='search'] | //input[contains(@class, 'input')] | //input[@type='search']"

        search_input = wait.until(EC.visibility_of_element_located((By.XPATH, search_xpath)))
        
        print("Entering the product name...")
        search_input.click()
        search_input.clear()
        search_input.send_keys("Apple iPhone 15 128GB Black")
        time.sleep(1)
        search_input.send_keys(Keys.ENTER)

        print("Waiting for the search results...")
        product_link_xpath = "//div[contains(@class, 'br-pp-ipd-shown')]//div//a"
        first_product = wait.until(EC.element_to_be_clickable((By.XPATH, product_link_xpath)))
        
        product_url = first_product.get_attribute("href")
        print(f"Found link: {product_url}")


        task, created = Task.objects.get_or_create(url=product_url, defaults={'status': 'New'})
        if created:
            print(f"Task successfully added: {product_url}")
        else:
            print(f"This link already exists in the database. Current status:{task.status}")
    except Exception as e:
        print(f"❌ Error: {e}")
        
    finally:
        driver.quit()
if __name__ == "__main__":
    create_search_task()