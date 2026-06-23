from flask import Flask, jsonify
from flask_cors import CORS
import json
import os

app = Flask(__name__)
CORS(app)

@app.route("/api/emotions")
def emotions():

    if os.path.exists("emotion_data.json"):
        with open("emotion_data.json", "r") as f:
            data = json.load(f)

        return jsonify(data)

    return jsonify({
        "happy": 0,
        "focused": 0,
        "neutral": 0,
        "bored": 0,
        "confused": 0,
        "frustrated": 0,
        "surprised": 0
    })

if __name__ == "__main__":
    app.run(debug=True)