import json
from tqdm import tqdm
import requests   

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'}
def download_source_code(url):
    r = requests.get(url, allow_redirects=True, headers=headers)
    with open(f'./source_code/{url.split("/")[-1]}', 'wb') as f:
        for chunk in r.iter_content(1024):
            f.write(chunk)

# Load the JSON data
with open('./data/data.json', 'r') as file:
    data = json.load(file)

for ext in tqdm(data.values()):
    download_link = ext['download_link']
    download_source_code(download_link)
