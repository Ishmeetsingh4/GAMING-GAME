
import os, random, secrets
from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__, static_folder="static", static_url_path="")
FLAG = os.environ["FLAG"]          
MAX_TRIES = 8
games = {}                         

@app.get("/")
def index():
    return send_from_directory("static", "index.html")

@app.post("/api/g1/start")
def start():
    token = secrets.token_urlsafe(16)
    games[token] = {"n": random.randint(1, 1000), "left": MAX_TRIES}
    return jsonify(token=token, left=MAX_TRIES)

@app.post("/api/g1/guess")
def guess():
    data = request.get_json(silent=True) or {}
    g = games.get(data.get("token"))
    try:
        val = int(data.get("value"))
    except (TypeError, ValueError):
        return jsonify(status="invalid"), 400
    if not g or g["left"] <= 0 or not 1 <= val <= 1000:
        return jsonify(status="invalid"), 400

    g["left"] -= 1
    if val == g["n"]:
        del games[data["token"]]
        return jsonify(status="win", left=g["left"], flag=FLAG)
    if g["left"] == 0:
        secret = g["n"]
        del games[data["token"]]
        return jsonify(status="lose", left=0, secret=secret)
    return jsonify(status="low" if val < g["n"] else "high", left=g["left"])

if __name__ == "__main__":
    app.run(port=5000)
