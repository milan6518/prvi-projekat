import requests
from bs4 import BeautifulSoup
import json
import math
import os
from dotenv import load_dotenv
import deepl
import time

load_dotenv()

deepl_client = deepl.DeepLClient(os.getenv("DEEPLKEY"))

def zipf_score(place, multiplier= 10, base= 0):
    return base + multiplier/math.log(place+1)

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}
WORD_URL = "https://sl.wiktionary.org/wiki/Dodatek:Najpogostejše_slovenske_besede/2000"

response = requests.get(WORD_URL, headers=HEADERS)
response.raise_for_status()
soup = BeautifulSoup(response.content, "html.parser")
table = soup.find("tbody", id="mwEg")

word_arr = []
for row in table.find_all("tr")[1:]:
    for el in row.find_all("td")[1:]:
        if el.text.strip() not in word_arr:
            word_arr.append(el.text.strip())

translation_arr = []
for i,word in enumerate(word_arr):
    translation_arr.append(deepl_client.translate_text(word, target_lang="EN-US", source_lang="SL").text)
    time.sleep(0.1)
    print(f"\r{i+1}/{len(word_arr)} translated", end="", flush=True)



data = {"seen":{},
        "not seen":{word:{"place":i+1, "score":zipf_score(i+1), "sentence":None, "word translation":translation_arr[i], "sentence translation":None} for i, word in enumerate(word_arr)},
        "epsilon":1.0
        }
with open("data.json", "w") as file:
    json.dump(data, file, ensure_ascii=False, indent=4)