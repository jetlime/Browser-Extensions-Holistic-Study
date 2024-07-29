import requests
from bs4 import BeautifulSoup
import time
import random
import json
import os
from tqdm import tqdm

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'}

# JSON file paths
links_file_path = "./data/firefox/links.json"
data_file_path = "./data/firefox/data.json"

# Create the data file if it does not exist with initial empty content
if not os.path.exists(data_file_path):
    with open(data_file_path, "w") as outfile:
        json.dump({}, outfile)

# Read the links JSON file
with open(links_file_path, "r", encoding="utf-8") as file:
    data = json.load(file)

result_dictionary = {}

# Process each page's links
for category in tqdm(data, position=0, leave=True):
    for page in tqdm(data[category], position=1, leave=False):
        for link in tqdm(data[category][page], position=2, leave=False):
            # Parse extension HTML page
            page_response = requests.get(link, headers=headers)
            soup = BeautifulSoup(page_response.content, "html.parser")
            time.sleep(random.randrange(0, 10) / 100)
            add_on_name = soup.find("h1", class_="AddonTitle")
            if add_on_name:
                add_on_name = add_on_name.text
                metadata = soup.find("div", class_="MetadataCard").findChildren("dl", recursive=False)

                badge_verified = soup.find("a", class_="PromotedBadge-link--recommended")
                badge_mozilla = soup.find("a", class_="PromotedBadge-link--line")

                if badge_verified:
                    badge = "Recommended"
                elif badge_mozilla:
                    badge = "In House Production"
                else:
                    badge = "N/A"

                users = metadata[0].find("dd").text.replace(",", "")
                try:
                    users = int(users)
                except ValueError:
                    users = 0

                reviews_amount = metadata[1].find("dd").text.replace(",", "")
                try:
                    reviews_amount = int(reviews_amount)
                except ValueError:
                    reviews_amount = 0
                
                reviews_star = metadata[2].find("dd").text.split(" ")[1]
                try:
                    reviews_star = float(reviews_star)
                except ValueError:
                    reviews_star = "N/A"

                description = soup.find("p", class_="Addon-summary")
                if description == None:
                    description == "N/A"
                else:
                    description = description.text
                permissions = {"required": [], "optional": []}
                
                permission_ = soup.find("section", class_="PermissionsCard")
                if permission_:
                    required_permissions = permission_.find("ul", class_="PermissionsCard-list--required")
                    if required_permissions:
                        for permission in required_permissions.find_all("li"):
                            permissions["required"].append(permission.text)
                            
                    optional_permissions = permission_.find("ul", class_="PermissionsCard-list--optional")
                    if optional_permissions:
                        for permission in optional_permissions.find_all("li"):
                            permissions["optional"].append(permission.text)

                last_update = soup.find("section", class_="AddonMoreInfo").find("div", class_="Card-contents").find("dd", class_="AddonMoreInfo-last-updated").text.split("(")[-1].strip()[:-1]
                download_link = soup.find("a", class_="InstallButtonWrapper-download-link")["href"]
                result_dictionary[add_on_name] = {
                    "description": description,
                    "users_amount": users,
                    "reviews_amount": reviews_amount,
                    "badge": badge,
                    "stars": reviews_star,
                    "permissions": permissions,
                    "last_update": last_update,
                    "download_link": download_link,
                }

                # Append to the JSON file
                with open(data_file_path, "r+") as outfile:
                    try:
                        # Load existing data
                        existing_data = json.load(outfile)
                    except json.JSONDecodeError:
                        existing_data = {}

                    # Update existing data with new data
                    existing_data.update(result_dictionary)
                    # Move the cursor to the beginning of the file
                    outfile.seek(0)
                    # Write updated data back to the file
                    json.dump(existing_data, outfile, indent=4, ensure_ascii=False)
