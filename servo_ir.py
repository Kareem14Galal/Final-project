import paho.mqtt.client as paho
from gpiozero import Servo, InputDevice
from time import sleep
import threading
import random

# Define GPIO pins
SERVO_FOOD_PIN = 17  # Servo for food dispenser
SERVO_DOOR_PIN = 18  # Servo for door
IR_PIN = 27          # IR sensor pin

# Setup servos and IR sensor using gpiozero
servo_food = Servo(SERVO_FOOD_PIN)
servo_door = Servo(SERVO_DOOR_PIN)
ir_sensor = InputDevice(IR_PIN, pull_up=False)

# MQTT callbacks
def on_connect(client, userdata, flags, rc):
    print(f"Connected with result code {rc}")
    client.subscribe("servo/command", qos=1)  # Subscribe to command topic

def on_message(client, userdata, msg):
    message = msg.payload.decode().strip().lower()
    print(f"Received message: {message} on topic {msg.topic}")
    if message == "i am hungry":
        servo_food.max()  # Open food servo to 180 degrees
        sleep(2)  # Wait 2 seconds
        servo_food.min()  # Close food servo back to 0 degrees
        print("food dropped")
        client.publish("servo/food", "we drop your cat food", qos=1)
        
def buzzer(client, userdata, msg):
    message = msg.payload.decode().strip().lower()
    print(f"Received message: {message} on topic {msg.topic}")
    if message == "plat":
        servo_food.max()  # Open food servo to 180 degrees
        sleep(2)  # Wait 2 seconds
        servo_food.min()  # Close food servo back to 0 degrees
        print("buzzer on")
        client.publish("buzzer", "we drop your cat play", qos=1)

def on_publish(client, userdata, mid):
    print(f"Message ID {mid} published")

# Setup MQTT client
client = paho.Client()
client.username_pw_set("BasmalaEhab", "B@s2442004")
client.tls_set()
client.on_connect = on_connect
client.on_message = on_message
client.on_publish = on_publish
client.buzzer = buzzer

# Connect to MQTT broker
client.connect("12e3c1c15bdd48368787154aef22a377.s1.eu.hivemq.cloud", 8883)
client.loop_start()

# Function to monitor IR sensor
def monitor_ir():
    while True:
        if not ir_sensor.is_active:  # Detect motion (active low)
            servo_door.max()  # Open door servo (max = 180 degrees)
            print("door closed now")
            client.publish("servo/door", "The door is closed", qos=1)
        sleep(0.1)  # Check every 0.1 seconds

# Start IR monitoring thread
ir_thread = threading.Thread(target=monitor_ir)
ir_thread.daemon = True
ir_thread.start()

# Initialize servos to closed position
servo_food.min()  # 0 degrees
servo_door.min()  # 0 degrees

# Main loop for publishing temperature
print("System ready. Listening for MQTT commands.")
try:
    while True:
        temp = random.randint(20, 30)  # Generate random temperature
        client.publish("sensor/temp", str(temp), qos=1)
        print(f"Published: {temp} to Topic: sensor/temp")
        sleep(2)  # Publish every 2 seconds
except KeyboardInterrupt:
    print("Shutting down...")
finally:
    client.loop_stop()
    client.disconnect()
