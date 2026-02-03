# backend/item_prices.py
import requests
import json
import sys
import os
import re
from typing import Dict, Any, Optional

HEADERS = {
    'User-Agent': 'OSRS Item Prices Script (contact@example.com)'
}

def get_item_mapping() -> Dict[str, int]:
    """Fetch item mapping from OSRS Wiki API"""
    url = "https://prices.runescape.wiki/api/v1/osrs/mapping"
    try:
        response = requests.get(url, headers=HEADERS)
        response.raise_for_status()
        data = response.json()
        
        # Create a mapping of name (lowercase) to ID
        mapping = {}
        for item in data:
            mapping[item['name'].lower()] = item['id']
        return mapping
    except Exception as e:
        print(f"Error fetching item mapping: {e}")
        return {}

def get_item_timeseries(item_id: int) -> Optional[Dict[str, Any]]:
    """Fetch item timeseries data"""
    # Using 24h timestep for daily trends
    url = f"https://prices.runescape.wiki/api/v1/osrs/timeseries?timestep=24h&id={item_id}"
    try:
        response = requests.get(url, headers=HEADERS)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error fetching timeseries for item {item_id}: {e}")
        return None

def get_latest_price(item_id: int) -> Optional[Dict[str, Any]]:
    """Fetch latest price for item"""
    url = f"https://prices.runescape.wiki/api/v1/osrs/latest?id={item_id}"
    try:
        response = requests.get(url, headers=HEADERS)
        response.raise_for_status()
        data = response.json()
        return data.get('data', {}).get(str(item_id))
    except Exception as e:
        print(f"Error fetching latest price for item {item_id}: {e}")
        return None

def sanitize_filename(name: str) -> str:
    """Sanitize filename by removing invalid characters"""
    return re.sub(r'[^a-zA-Z0-9 _-]', '_', name)

def fetch_item_data(item_name: str):
    """Main function to fetch and save item data"""
    print(f"Fetching data for item: {item_name}")
    
    mapping = get_item_mapping()
    item_id = mapping.get(item_name.lower())
    
    if not item_id:
        print(f"Item '{item_name}' not found.")
        return

    print(f"Found item ID: {item_id}")

    timeseries = get_item_timeseries(item_id)
    latest = get_latest_price(item_id)
    
    if not timeseries:
        print("Failed to fetch timeseries data.")
        return

    data = {
        'item_name': item_name,
        'item_id': item_id,
        'latest': latest,
        'timeseries': timeseries.get('data', [])
    }
    
    sanitized_name = sanitize_filename(item_name)
    # Ensure directory exists
    os.makedirs('backend/item_prices', exist_ok=True)
    filepath = f'backend/item_prices/{sanitized_name}.json'
    
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=4)
        
    print(f"Data saved to {filepath}")

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python item_prices.py fetch_item <item_name>")
        sys.exit(1)
    
    command = sys.argv[1]
    # Join remaining arguments to allow spaces in item names (e.g., "Abyssal whip")
    item_name = " ".join(sys.argv[2:]) 
    
    if command == 'fetch_item':
        fetch_item_data(item_name)
    else:
        print(f"Unknown command: {command}")