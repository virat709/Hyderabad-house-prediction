import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import os

def scrape_commonfloor(pages=1, city="hyderabad"):
    """
    Scrapes real estate listings from CommonFloor for a specific city.
    """
    base_url = f"https://www.commonfloor.com/{city}-property/for-sale"
    data = []

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    for page in range(1, pages + 1):
        print(f"Scraping page {page}...")
        url = f"{base_url}?page={page}"
        
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # CommonFloor listing cards often have specific classes. 
            # Based on general structure analysis (classes might change, so we look for patterns)
            listings = soup.find_all('div', class_='s-card') # Adjust selector if needed based on inspection
            
            # If standard class not found, try a broader search for listing containers
            if not listings:
                listings = soup.find_all('div', {'data-tracking': True}) # Many sites use data-tracking on cards

            if not listings:
                 # Fallback to generic potential containers
                listings = soup.select('.s-card-content')

            print(f"Found {len(listings)} listings (HTML fallback) on page {page}")
            
            # 1. Try JSON extraction (Preferred)
            import re
            import json
            script_pattern = re.compile(r"window\.stateFromServer\.query\s*=\s*'({.*?})';")
            match = script_pattern.search(response.text)
            
            if match:
                try:
                    json_str = match.group(1)
                    data_json = json.loads(json_str)
                    if 'query' in data_json and 'serpDetails' in data_json['query']:
                        json_listings = data_json['query']['serpDetails']
                        print(f"Found {len(json_listings)} listings via JSON on page {page}")
                        
                        for item in json_listings:
                            try:
                                title = item.get('title')
                                price = item.get('price')
                                area = item.get('property_area')
                                location = item.get('cfAreaName')
                                bhk = item.get('bhk')
                                link = "https://www.commonfloor.com" + item.get('url') if item.get('url') else None
                                
                                if title:
                                    data.append({
                                        'Title': title,
                                        'Price': price,
                                        'Area': area,
                                        'Location': location,
                                        'BHK': bhk,
                                        'Link': link
                                    })
                            except Exception as e:
                                print(f"Error parsing JSON item: {e}")
                        continue # Skip HTML parsing if JSON worked
                except Exception as e:
                    print(f"JSON parsing failed: {e}")

            # 2. HTML Fallback (Existing logic)
            if not listings and page == 1:
                with open("debug_page.html", "w", encoding="utf-8") as f:
                    f.write(soup.prettify())
                print("Saved debug_page.html for inspection.")

            for listing in listings:
                try:
                    # Title often contains BHK and Location
                    title_elem = listing.find('h2') or listing.find('a', class_='s-text-uc')
                    if not title_elem:
                        continue
                    title = title_elem.get_text(strip=True)
                    
                    # Price
                    price_elem = listing.find(class_='s-card-price') or listing.find(text=lambda t: 'Cr' in t or 'Lakh' in t if t else False)
                    price = price_elem.get_text(strip=True) if price_elem else None
                    if price_elem and not isinstance(price_elem, str): # if it's a tag
                         price = price_elem.get_text(strip=True)

                    # Area
                    area_elem = listing.find(text=lambda t: 'sq.ft' in str(t).lower())
                    area = area_elem.strip() if area_elem else None
                    
                    # Link
                    link_elem = listing.find('a', href=True)
                    link = "https://www.commonfloor.com" + link_elem['href'] if link_elem else None

                    if title:
                         # Try to extract location if not in JSON
                        location_guess = title.split(' in ')[-1] if ' in ' in title else None

                        data.append({
                            'Title': title,
                            'Price': price,
                            'Area': area,
                            'Location': location_guess,
                            'BHK': None, # HTML parsing might miss this easily, handle in preprocessing
                            'Link': link
                        })
                except Exception as e:
                    print(f"Error parsing listing: {e}")
                    continue
            
            # Be nice to the server
            time.sleep(random.uniform(1, 3))

        except Exception as e:
            print(f"Failed to scrape page {page}: {e}")
            break
            
    df = pd.DataFrame(data)
    
    # Save raw data
    os.makedirs('data', exist_ok=True)
    output_path = f"data/{city}_real_estate_raw.csv"
    df.to_csv(output_path, index=False)
    print(f"Scraping completed. Saved {len(df)} listings to {output_path}")
    return df

if __name__ == "__main__":
    # Test run with just 2 pages
    scrape_commonfloor(pages=2)
