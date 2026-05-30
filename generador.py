import json
import re
import os

M3U_FILE = "lista.m3u"
OUTPUT_DIR = "public"  # Carpeta que subiremos a GitHub

os.makedirs(OUTPUT_DIR, exist_ok=True)

def parse_m3u():
    if not os.path.exists(M3U_FILE): return []
    channels, current = [], {}
    with open(M3U_FILE, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if line.startswith("#EXTINF:"):
                group = re.search(r'group-title="([^"]+)"', line)
                logo = re.search(r'tvg-logo="([^"]+)"', line)
                channels.append({
                    "name": line.split(",")[-1].strip(),
                    "category_name": group.group(1) if group else "General",
                    "stream_icon": logo.group(1) if logo else ""
                })
            elif line.startswith("http") and channels:
                channels[-1]["url"] = line
    return channels

channels = parse_m3u()
categories = list(set(ch["category_name"] for ch in channels))

# 1. Crear el login falso (player_api.php)
login_data = {
    "user_info": {"auth": 1, "status": "Active", "username": "user", "exp_date": "1779926400"},
    "server_info": {"server_protocol": "http", "friendly_name": "GitHub Spoof"}
}
with open(f"{OUTPUT_DIR}/player_api.php", "w", encoding="utf-8") as f:
    json.dump(login_data, f)

# 2. Crear las categorías para TiviMate/Smarters
cats_json = [{"category_id": str(i), "category_name": cat, "parent_id": 0} for i, cat in enumerate(categories)]
os.makedirs(f"{OUTPUT_DIR}/get_live_categories", exist_ok=True)
# Guardamos tanto en carpetas como en archivos para asegurar que Roku lo encuentre
with open(f"{OUTPUT_DIR}/get_live_categories/index.html", "w", encoding="utf-8") as f: json.dump(cats_json, f)

# 3. Crear la lista de canales
streams_json = []
for i, ch in enumerate(channels):
    c_id = str(categories.index(ch["category_name"]))
    streams_json.append({
        "num": i + 1, "name": ch["name"], "stream_id": i + 1,
        "stream_icon": ch["stream_icon"], "category_id": c_id,
        "direct_source": ch["url"],
        "container_extension": "ts"
    })
os.makedirs(f"{OUTPUT_DIR}/get_live_streams", exist_ok=True)
with open(f"{OUTPUT_DIR}/get_live_streams/index.html", "w", encoding="utf-8") as f: json.dump(streams_json, f)

print("¡Archivos listos en la carpeta 'public'!")
