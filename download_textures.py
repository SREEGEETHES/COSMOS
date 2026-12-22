import os
import urllib.request

urls = {
    "sun.jpg": "https://www.solarsystemscope.com/textures/download/2k_sun.jpg",
    "moon.jpg": "https://www.solarsystemscope.com/textures/download/2k_moon.jpg",
    "mercury.jpg": "https://www.solarsystemscope.com/textures/download/2k_mercury.jpg",
    "venus.jpg": "https://www.solarsystemscope.com/textures/download/2k_venus_surface.jpg",
    "mars.jpg": "https://www.solarsystemscope.com/textures/download/2k_mars.jpg",
    "jupiter.jpg": "https://www.solarsystemscope.com/textures/download/2k_jupiter.jpg",
    "saturn.jpg": "https://www.solarsystemscope.com/textures/download/2k_saturn.jpg",
    "saturn_ring.png": "https://www.solarsystemscope.com/textures/download/2k_saturn_ring_alpha.png",
    "milky_way.jpg": "https://www.solarsystemscope.com/textures/download/2k_stars_milky_way.jpg",
}

os.makedirs("frontend/public/textures", exist_ok=True)

for name, url in urls.items():
    path = f"frontend/public/textures/{name}"
    if not os.path.exists(path):
        print(f"Downloading {name}...")
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req) as response, open(path, 'wb') as out_file:
                out_file.write(response.read())
        except Exception as e:
            print(f"Failed to download {name}: {e}")
            # Fallback to Wikimedia for milky way if 403 or something
            if name == "milky_way.jpg":
                fallback = "https://upload.wikimedia.org/wikipedia/commons/e/ea/Equirectangular_projection_SW.jpg"
                print(f"Downloading fallback for {name}...")
                req = urllib.request.Request(fallback, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req) as response, open(path, 'wb') as out_file:
                    out_file.write(response.read())
