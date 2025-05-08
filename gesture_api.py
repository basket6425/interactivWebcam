from flask import Flask
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

current_gesture = {"gesture": "play"}

@app.route("/gesture")
def get_gesture():
    gesture = current_gesture["gesture"]
    current_gesture["gesture"] = "idle" 
    return gesture

def set_gesture(new_gesture):
    current_gesture["gesture"] = new_gesture
