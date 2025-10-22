# backend/app.py
import os
import json
import threading
from time import sleep
import random
from flask import Flask, jsonify, render_template
from flask_socketio import SocketIO
import paho.mqtt.client as mqtt
import time
# Configuration MQTT
MQTT_BROKER = os.getenv("MQTT_BROKER", "test.mosquitto.org")  # Au lieu de "localhost"
MQTT_PORT = int(os.getenv("MQTT_PORT", 1883))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "smartwatch/heart")

# Flask + SocketIO
app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'  # pas d'auth pour ce projet
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

# MQTT client setup
mqtt_client = mqtt.Client()

def process_heart_rate(payload: dict):
    """
    Exemple de traitement simple :
    - Classer l'état : normal / high / low
    - Retourner un dict prêt à envoyer au frontend
    """
    hr = payload.get("heart_rate")
    status = "unknown"
    if hr is None:
        status = "no_data"
    else:
        if hr > 100:
            status = "high"   # alerte
        elif hr < 50:
            status = "low"    # alerte
        else:
            status = "normal"
    result = {
        "device_id": payload.get("device_id"),
        "timestamp": payload.get("timestamp"),
        "heart_rate": hr,
        "status": status
    }
    return result

def on_connect(client, userdata, flags, rc):
    print("Connected to MQTT broker:", MQTT_BROKER, "rc:", rc)
    client.subscribe(MQTT_TOPIC)
    print("Subscribed to topic:", MQTT_TOPIC)

def on_message(client, userdata, msg):
    print("Raw MQTT message:", msg.payload.decode())
    try:
        payload = json.loads(msg.payload.decode())
    except Exception as e:
        print("Invalid MQTT message:", e)
        return
    processed = process_heart_rate(payload)
    # Émettre via Socket.IO
    socketio.emit('heart_rate', processed, callback=lambda: print("Emission réussie !"))
    print("Forwarded to frontend:", processed)

mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message
mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
mqtt_client.loop_start()

@app.route("/health")
def health():
    return jsonify({"status": "ok", "mqtt_broker": MQTT_BROKER})

@app.route("/test_emit")
def test_emit():
    socketio.emit('heart_rate', {
        'device_id': 'test_device',
        'timestamp': int(time.time()),
        'heart_rate': 80,
        'status': 'normal'
    })
    return jsonify({"status": "test emission sent"})

@app.route('/')
def index():
    return render_template('index.html')

if __name__ == "__main__":
    # Note: utilisation de eventlet (installé via requirements) pour SocketIO
    print("Starting backend (Flask + SocketIO). Broker:", MQTT_BROKER)
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)