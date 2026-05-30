from flask import Flask, request, jsonify
import re
import os

app = Flask(__name__)
M3U_FILE = "lista.m3u"

def parse_m3u():
    """Lee el archivo M3U local y lo organiza por grupos/categorías."""
    if not os.path.exists(M3U_FILE):
        return []
    
    channels = []
    current_channel = {}
    
    with open(M3U_FILE, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if line.startswith("#EXTINF:"):
                # Extrae el nombre del canal y el grupo
                group_match = re.search(r'group-title="([^"]+)"', line)
                logo_match = re.search(r'tvg-logo="([^"]+)"', line)
                
                group = group_match.group(1) if group_match else "General"
                logo = logo_match.group(1) if logo_match else ""
                name = line.split(",")[-1].strip()
                
                current_channel = {
                    "name": name,
                    "category_name": group,
                    "stream_icon": logo
                }
            elif line.startswith("http") and current_channel:
                current_channel["url"] = line
                channels.append(current_channel)
                current_channel = {}
                
    return channels

@app.route("/player_api.php")
def player_api():
    # Captura la acción que pide la app de IPTV
    action = request.args.get("action")
    channels = parse_m3u()
    
    # Simula la autenticación inicial de Xtream Codes
    if not action:
        return jsonify({
            "user_info": {
                "auth": 1,
                "status": "Active",
                "username": request.args.get("username", "user"),
                "exp_date": "1779926400" # Año 2026+
            },
            "server_info": {
                "server_protocol": "http",
                "friendly_name": "Local Spoof Server"
            }
        })

    # Devuelve las categorías extraídas del M3U
    if action == "get_live_categories":
        categories = list(set(ch["category_name"] for ch in channels))
        return jsonify([
            {"category_id": str(i), "category_name": cat, "parent_id": 0}
            for i, cat in enumerate(categories)
        ])

    # Devuelve los canales pertenecientes a cada categoría
    if action == "get_live_streams":
        categories = list(set(ch["category_name"] for ch in channels))
        cat_id = request.args.get("category_id")
        
        stream_list = []
        for i, ch in enumerate(channels):
            c_id = str(categories.index(ch["category_name"]))
            if not cat_id or cat_id == c_id:
                stream_list.append({
                    "num": i + 1,
                    "name": ch["name"],
                    "stream_id": i + 1,
                    "stream_icon": ch["stream_icon"],
                    "category_id": c_id,
                    "direct_source": ch["url"] # Redirige al stream original
                })
        return jsonify(stream_list)

    return jsonify([])

# Endpoint oculto para redirigir el video cuando la app intente reproducir
@app.route("/live/<username>/<password>/<int:stream_id>.ts")
@app.route("/live/<username>/<password>/<int:stream_id>")
def stream_redirect(username, password, stream_id):
    channels = parse_m3u()
    try:
        # Busca el canal por su ID simulado y redirige al cliente al streaming real
        target_url = channels[stream_id - 1]["url"]
        return "", 302, {"Location": target_url}
    except:
        return "Canal no encontrado", 404

if __name__ == "__main__":
    # Escucha en todas las IPs de tu red local en el puerto 5000
    app.run(host="0.0.0.0", port=5000, debug=True)
