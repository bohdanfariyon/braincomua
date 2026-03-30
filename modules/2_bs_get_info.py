import os
import sys
import django
import requests
from bs4 import BeautifulSoup
from load_django import *
import re

def get_headers():
    return {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
        "Accept-Language": "uk,en;q=0.9",
        "Referer": "https://brain.com.ua/",
    }

def scrape_product(url):
    response = requests.get(url, headers=get_headers(), timeout=15)
    if response.status_code != 200:
        raise Exception(f"Error loading page: {response.status_code}")
    
    soup = BeautifulSoup(response.content, 'html.parser')
    data = {}

    # 1. title
    title_tag = soup.find('h1', class_='main-title')
    data['full_name'] = title_tag.text.strip() if title_tag else None

    # 2. price
    price_wrapper = soup.find('div', class_='price-wrapper')
    if price_wrapper:
        data['price_regular'] = price_wrapper.find('span').text.strip() if price_wrapper.find('span') else None
    
    promo_price = soup.find('span', id='new_price')
    data['price_promo'] = promo_price.text.strip() if promo_price else None

    # 3. Photos (searching all slides, as slick-active is added via JS)
    photos = []
    # We look for slide blocks that usually have attributes for lazy-load
    photo_blocks = soup.select('.br-pr-main-block img')
    for img in photo_blocks:
        src = img.get('src') or img.get('data-src') or img.get('data-lazy')
        if src and 'http' in src:
            photos.append(src)
    data['photos'] = list(set(photos)) # Remove duplicates

    # 4. Product code
    code_tag = soup.select_one('#product_code .br-pr-code-val')
    data['product_code'] = code_tag.text.strip() if code_tag else None

    # 5. Number of reviews
    reviews_tag = soup.select_one('.reviews-count span')
    data['reviews_count'] = reviews_tag.text.strip() if reviews_tag else "0"

    # 6. Characteristics 
    specs = {}
    chr_items = soup.find_all('div', class_='br-pr-chr-item')
    for item in chr_items:
        all_spans = item.find_all('span')
        for i in range(0, len(all_spans), 2):
            if i + 1 < len(all_spans):
                key = all_spans[i].text.strip().replace(':', '')
                raw_val = all_spans[i+1].text.strip()
                clean_val = " ".join(raw_val.split()) 
                
                if key:
                    specs[key] = clean_val
    
    data['specifications'] = specs

    # 7. Extract individual fields from the characteristics dictionary
    data['manufacturer'] = specs.get('Виробник') or specs.get('Бренд')
    data['color'] = specs.get('Колір')
    data['memory_capacity'] = specs.get("Вбудована пам\'ять") or specs.get('Пам\'ять')
    data['screen_diagonal'] = specs.get('Діагональ екрану')
    data['display_resolution'] = specs.get('Роздільна здатність екрану')
    
    data['link'] = url
    return data

def run_parser():
    new_tasks = Task.objects.filter(status="New")
    print(f"Tasks found: {new_tasks.count()}")

    for task in new_tasks:
        try:
            print(f"--- Processing: {task.url} ---")
            task.status = "Processing"
            task.save()

            result = scrape_product(task.url)
            

            #for key, value in result.items():
                #print(f"{key}: {value}")


            Phone.objects.create(**result)
            
            task.status = "Done"
            task.error_message = None
        except Exception as e:
            print(f"❌ ПОМИЛКА: {str(e)}")
            task.status = "Error"
            task.error_message = str(e)
        
        task.save()

if __name__ == "__main__":
    run_parser()