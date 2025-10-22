# simulator/smartwatch_simulator.py
import time
import json
import random
import argparse
import paho.mqtt.client as mqtt

parser = argparse.ArgumentParser(description="Simulate a smartwatch publishing heart rate to MQTT.")
parser.add_argument("--broker", default="test.mosquitto.org", help="MQTT broker address")  # Changez de "localhost" à "test.mosquitto.org"
parser.add_argument("--port", type=int, default=1883, help="MQTT broker port")  # Port standard 1883
parser.add_argument("--topic", default="smartwatch/heart", help="MQTT topic to publish")
parser.add_argument("--interval", type=float, default=2.0, help="Publish interval in seconds")
args = parser.parse_args()

client = mqtt.Client()

def on_connect(client, userdata, flags, rc):
    print("Connected to MQTT broker with result code", rc)

client.on_connect = on_connect
client.connect(args.broker, args.port, 60)
client.loop_start()

try:
    while True:
        # Simuler une lecture BPM réaliste
        heart_rate = random.randint(55, 110)
        payload = {
            "device_id": "sim_watch_01",
            "timestamp": int(time.time()),
            "heart_rate": heart_rate
        }
        msg = json.dumps(payload)
        client.publish(args.topic, msg)
        print(f"Published to {args.topic}: {msg}")
        time.sleep(args.interval)
except KeyboardInterrupt:
    print("Stopping simulator...")
finally:
    client.loop_stop()
    client.disconnect()
