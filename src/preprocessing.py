import pandas as pd
import numpy as np
import re

def clean_price(price_str):
    if not isinstance(price_str, str):
        return None
    price_str = price_str.strip().lower()
    value = float(re.findall(r"[\d\.]+", price_str)[0])
    
    if 'cr' in price_str:
        return value * 10000000
    elif 'l' in price_str or 'lakh' in price_str:
        return value * 100000
    else:
        # Assume raw number is just price (unlikely in this dataset but good fallback)
        return value

def clean_area(area_str):
    if not isinstance(area_str, str) and not isinstance(area_str, (int, float)):
        return None
    try:
        if isinstance(area_str, (int, float)):
            return float(area_str)
        # Handle "1200 sq.ft" etc
        area_str = str(area_str).lower().replace(',', '')
        val = re.findall(r"[\d\.]+", area_str)
        return float(val[0]) if val else None
    except:
        return None

def clean_bhk(bhk_str):
    if pd.isna(bhk_str) or bhk_str == '':
        return 0 # Treat plots as 0 BHK
    try:
        val = re.findall(r"\d+", str(bhk_str))
        return int(val[0]) if val else 0
    except:
        return 0

def preprocess_data(input_path="data/hyderabad_real_estate_raw.csv", output_path="data/processed_data.csv"):
    df = pd.read_csv(input_path)
    
    # 1. Clean Target (Price)
    df['Price_Clean'] = df['Price'].apply(clean_price)
    
    # 2. Clean Features
    df['Area_Clean'] = df['Area'].apply(clean_area)
    df['BHK_Clean'] = df['BHK'].apply(clean_bhk)
    
    # Fill missing Location
    df['Location'] = df['Location'].fillna('Unknown')
    
    # Drop rows with missing Price or Area
    df.dropna(subset=['Price_Clean', 'Area_Clean'], inplace=True)
    
    # Remove outliers (Simple IQR for Price/Area)
    # Price
    Q1 = df['Price_Clean'].quantile(0.05)
    Q3 = df['Price_Clean'].quantile(0.95)
    df = df[(df['Price_Clean'] >= Q1) & (df['Price_Clean'] <= Q3)]

    # Save
    df.to_csv(output_path, index=False)
    print(f"Preprocessing complete. Saved {len(df)} rows to {output_path}")
    print(df[['Price', 'Price_Clean', 'Area', 'Area_Clean']].head())
    return df

if __name__ == "__main__":
    preprocess_data()
