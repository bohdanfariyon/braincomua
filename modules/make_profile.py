import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

new_profile_title = "my_project_profile"
profile_path = os.path.join(os.getcwd(), new_profile_title)

options = webdriver.ChromeOptions()
options.add_argument(f"user-data-dir={profile_path}")

print(f"Создание профиля в: {profile_path}")
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)


driver.get("https://brain.com.ua/")
print("Please accept cookies in the browser that opens and close it.")
time.sleep(30) 

driver.quit()