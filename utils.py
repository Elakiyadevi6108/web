import os
import requests
from PIL import Image

# Placeholder plant identification. Replace with an ML model or external API.
def identify_plant_stub(image_path: str) -> str:
    # naive stub: look at filename and basic heuristics
    fname = os.path.basename(image_path).lower()
    if 'tomato' in fname:
        return 'Tomato'
    if 'rice' in fname:
        return 'Rice'
    if 'mango' in fname:
        return 'Mango'
    # Try simple image size heuristic (not reliable — used as placeholder)
    try:
        im = Image.open(image_path)
        w, h = im.size
        if w > 2000 or h > 2000:
            return 'Tree-like'
    except Exception:
        pass
    return 'Unknown'


def fetch_weather(city: str) -> str:
    key = os.getenv('OPENWEATHER_API_KEY')
    if not key:
        raise RuntimeError('OPENWEATHER_API_KEY not set')
    url = f'https://api.openweathermap.org/data/2.5/weather?q={city}&appid={key}&units=metric'
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    data = r.json()
    desc = data['weather'][0]['description']
    temp = data['main']['temp']
    return f"{desc}, {temp} °C"
