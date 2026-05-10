import os
import requests
import pandas as pd
from bs4 import BeautifulSoup
import time

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

STARS_A_SCRAPER = {
    "USA": {
        "actors": [
            "Timothee_Chalamet", "Zendaya", "Jacob_Elordi",
            "Florence_Pugh", "Austin_Butler", "Ryan_Gosling",
            "Ana_de_Armas", "Pedro_Pascal", "Margot_Robbie",
            "Andrew_Garfield"
        ],
        "directors": [
            "Greta_Gerwig", "Denis_Villeneuve", "Jordan_Peele",
            "Ryan_Coogler", "Chloe_Zhao"
        ]
    },
    "France": {
        "actors": [
            "Lea_Seydoux", "Noemie_Merlant", "Vincent_Lindon",
            "Omar_Sy", "Marion_Cotillard", "Adele_Exarchopoulos",
            "Tahar_Rahim", "Louis_Garrel"
        ],
        "directors": [
            "Audrey_Diwan", "Julia_Ducournau", "Jacques_Audiard",
            "Francois_Ozon", "Nicolas_Bedos"
        ]
    }
}

def scrape_wikipedia_person(name_wiki):
    url = "https://en.wikipedia.org/wiki/" + name_wiki
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(r.text, "lxml")
        infobox = soup.find("table", {"class": "infobox"})
        data = {"wiki_name": name_wiki, "wiki_url": url}

        if infobox:
            rows = infobox.find_all("tr")
            for row in rows:
                header = row.find("th")
                value  = row.find("td")
                if header and value:
                    key = header.get_text(strip=True).lower()
                    val = value.get_text(separator=" ", strip=True)[:150]
                    if "born" in key:
                        data["born"] = val
                    elif "occupation" in key or "known" in key:
                        data["occupation"] = val
                    elif "years" in key:
                        data["years_active"] = val
                    elif "award" in key:
                        data["awards_wiki"] = val

        intro = soup.find("div", {"id": "mw-content-text"})
        if intro:
            first_para = intro.find("p")
            if first_para:
                data["intro"] = first_para.get_text(strip=True)[:300]

        return data

    except Exception as e:
        print("[scraper] Erreur " + name_wiki + " : " + str(e))
        return {"wiki_name": name_wiki, "error": str(e)}

def scrape_all():
    rows = []
    total = sum(len(v) for roles in STARS_A_SCRAPER.values() for v in roles.values())
    count = 0

    for country, roles in STARS_A_SCRAPER.items():
        for role, names in roles.items():
            role_clean = "actor" if role == "actors" else "director"
            for name in names:
                count += 1
                print("[scraper] " + str(count) + "/" + str(total) + " — " + name)
                data = scrape_wikipedia_person(name)
                data["country"] = country
                data["role"]    = role_clean
                data["name"]    = name.replace("_", " ")
                rows.append(data)
                time.sleep(1.0)

    df = pd.DataFrame(rows)
    os.makedirs("data/raw/scraping", exist_ok=True)
    df.to_csv("data/raw/scraping/wikipedia_bios.csv", index=False)
    print("[scraper] " + str(len(df)) + " biographies scraped -> data/raw/scraping/wikipedia_bios.csv")
    return df

if __name__ == "__main__":
    scrape_all()
