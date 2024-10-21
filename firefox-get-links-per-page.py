import requests
from bs4 import BeautifulSoup
import time
import random
import json
from tqdm import tqdm

json_file_path = "./data/firefox/links.json"


BASE_URL = "https://addons.mozilla.org"
URL = f"{BASE_URL}/firefox/extensions/categories"
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'}
 
page = requests.get(URL, headers=headers)

soup = BeautifulSoup(page.content, "html.parser")
categories = soup.find("section", class_="CategoriesPage").find("div", class_="Card-contents").find("ul").find_all('li')

result_dictionary = {}
for category in tqdm(categories, position=0, leave=True):
    result_dictionary[category.text] = {}
    category_url = f"{BASE_URL}{category.find('a')['href']}"
    page = requests.get(category_url, headers=headers)
    soup = BeautifulSoup(page.content, "html.parser")
    last_page_number = int(soup.find("div", class_="Paginate-page-number").text.split("of")[-1].strip())

    for i in tqdm(range(1,last_page_number+1), position=1, leave=False):
        # Navigate to next page
        page = requests.get(f"{category_url}?page={i}", headers=headers)
        soup = BeautifulSoup(page.content, "html.parser")
        time_buffer = random.randrange(1,10)/100
        time.sleep(time_buffer)


        result_dictionary[category.text][str(i)] = []

        add_on_list = soup.find("ul", class_="AddonsCard-list")
        # finding all <li> tags 
        text = list(add_on_list.descendants)

        # Find all <li> tags within the <ul> element
        li_tags = add_on_list.find_all("li")

        # Iterate over each <li> tag
        for li in li_tags:
            # Find the <h2> tag within the current <li> tag
            extension_link = li.find("h2").find("a")["href"]
            extension_link = f"{BASE_URL}{extension_link}"
            
            # If an <h2> tag is found, print its content
            if extension_link:
                result_dictionary[category.text][str(i)].append(extension_link)

print(result_dictionary.keys())
# Append to the JSON file
with open(json_file_path, "w") as outfile:
    # Write updated data back to the file
    json.dump(result_dictionary, outfile, indent=4, ensure_ascii=False)
