from tqdm import tqdm
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
import os
import json

links_file_path = "./data/chrome/links.json"

# Create the data file if it does not exist with initial empty content
if not os.path.exists(links_file_path):
    with open(links_file_path, "w") as outfile:
        json.dump({}, outfile)

driver = webdriver.Firefox(firefox_binary="/usr/bin/firefox-esr")

BASE_URL = "https://chromewebstore.google.com"
driver.get(f"{BASE_URL}/category/extensions?hl=en-GB")

categories = driver.find_element(By.XPATH, '//nav[@aria-label="Category navigation menu"]').find_elements(By.TAG_NAME, "li")
categories_url = []
for category in categories:
    if category.text != '':
        categories_url.append(f"{BASE_URL}{category.get_attribute('data-url')}")


url_per_category = {}
for category_url in tqdm(categories_url):
    url_per_category[category_url.split("/")[6]] = []
    driver.get(category_url)
    extensions = driver.find_element(By.TAG_NAME, "main").find_element(By.TAG_NAME, "div").find_elements(By.CSS_SELECTOR, ":scope > div")[1:]
    for extension in extensions:
        if extension.get_attribute("data-item-id"):
            extension_url = f"{BASE_URL}/detail/{extension.find_element(By.TAG_NAME, 'p').text.replace(' ', '-')}/{extension.get_attribute('data-item-id')}"
            url_per_category[category_url.split("/")[6]].append(extension_url)
            # Append to the JSON file
    click_next_page_button = extensions[-1].find_element(By.TAG_NAME, "button")
    
    driver.execute_script('arguments[0].click();',  click_next_page_button)
    print(len(extensions))
    

    myElement = driver.find_element("xpath","//span[contains(.,'Load more')]")

    driver.execute_script("arguments[0].click();", myElement);  

    extensions = driver.find_element(By.TAG_NAME, "main").find_element(By.TAG_NAME, "div").find_elements(By.CSS_SELECTOR, ":scope > div")[1:]
    print(len(extensions))
    # for extension in extensions:
    #     if extension.get_attribute("data-item-id"):
    #         extension_url = f"{BASE_URL}/detail/{extension.find_element(By.TAG_NAME, 'p').text.replace(' ', '-')}/{extension.get_attribute('data-item-id')}"
    #         url_per_category[category_url.split("/")[6]].append(extension_url)
    #         # Append to the JSON file

with open(links_file_path, "w") as outfile:
        json.dump(url_per_category, outfile, ensure_ascii=False)

driver.close()