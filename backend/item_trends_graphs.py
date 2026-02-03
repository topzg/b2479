# backend/item_trends_graphs.py
import json
import sys
import os
import plotly.graph_objects as go
from datetime import datetime
import re

def sanitize_filename(name: str) -> str:
    """Sanitize filename by removing invalid characters"""
    return re.sub(r'[^a-zA-Z0-9 _-]', '_', name)

def generate_graph(item_name: str):
    """Generate price trend graph for an item"""
    sanitized_name = sanitize_filename(item_name)
    json_path = f'backend/item_prices/{sanitized_name}.json'
    
    if not os.path.exists(json_path):
        print(f"Data file not found: {json_path}")
        print("Please run item_prices.py first to fetch data.")
        return
        
    try:
        with open(json_path, 'r') as f:
            data = json.load(f)
    except json.JSONDecodeError:
        print(f"Error decoding JSON from {json_path}")
        return
        
    timeseries = data.get('timeseries', [])
    
    if not timeseries:
        print("No timeseries data found.")
        return
        
    dates = []
    prices_high = []
    prices_low = []
    
    for entry in timeseries:
        # timestamp is in seconds
        dt = datetime.fromtimestamp(entry['timestamp'])
        dates.append(dt)
        prices_high.append(entry.get('avgHighPrice'))
        prices_low.append(entry.get('avgLowPrice'))
        
    fig = go.Figure()
    
    # Handle None values in prices
    clean_dates_high = [d for d, p in zip(dates, prices_high) if p is not None]
    clean_prices_high = [p for p in prices_high if p is not None]
    
    clean_dates_low = [d for d, p in zip(dates, prices_low) if p is not None]
    clean_prices_low = [p for p in prices_low if p is not None]
    
    # Add high price trace
    fig.add_trace(go.Scatter(
        x=clean_dates_high,
        y=clean_prices_high,
        mode='lines',
        name='High Price',
        line=dict(color='red', width=2),
        hovertemplate='Date: %{x}<br>High Price: %{y:,} gp<extra></extra>'
    ))
    
    # Add low price trace
    fig.add_trace(go.Scatter(
        x=clean_dates_low,
        y=clean_prices_low,
        mode='lines',
        name='Low Price',
        line=dict(color='blue', width=2),
        hovertemplate='Date: %{x}<br>Low Price: %{y:,} gp<extra></extra>'
    ))
    
    # Update layout
    fig.update_layout(
        title=f"{item_name} Price Trends",
        xaxis_title="Date",
        yaxis_title="Price (gp)",
        hovermode='x unified',
        template='plotly_dark',
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=50, r=50, t=80, b=50)
    )
    
    # Ensure directory exists
    os.makedirs('backend/item_graphs', exist_ok=True)
    graph_path = f'backend/item_graphs/{sanitized_name}.png'
    
    # Save as PNG
    fig.write_image(graph_path, width=1200, height=800, scale=2)
    print(f"Graph saved to {graph_path}")

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python item_trends_graphs.py generate_graph <item_name>")
        sys.exit(1)
    
    command = sys.argv[1]
    # Join remaining arguments to allow spaces in item names
    item_name = " ".join(sys.argv[2:]) 
    
    if command == 'generate_graph':
        generate_graph(item_name)
    else:
        print(f"Unknown command: {command}")