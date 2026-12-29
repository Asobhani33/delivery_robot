"""Phone page: a small web page with one button per room.

Phone browser --> Flask (this program) --> /delivery_orders --> delivery_order.py

Open http://<laptop IP>:5000 on a phone in the same Wi-Fi network.
An order is lost if delivery_order.py is not running when the button is pressed.
"""
from flask import Flask, redirect,  request
import rclpy
from std_msgs.msg import String

app = Flask(__name__)

# This program is also a ROS node, so it can publish orders.
rclpy.init()
node =rclpy.create_node("phone_page")
pub = node.create_publisher(String, "/delivery_orders", 10)


# The buttons must use the same room names as rooms.yaml.
PAGE = """
<h1>Delivery robot</h1>
<form action="/order" method="post">
  <button name="room" value="room 1">Room 1</button>
  <button name="room" value="room 2">Room 2</button>
  <button name="room" value="room 3">Room 3</button>
  <button name="room" value="room 4">Room 4</button>
</form>
"""
# The address "/" shows the page.
@app.route("/")
def home():
    return PAGE


# Pressing a button sends the room name to "/order".
@app.route("/order", methods=["post"])
def order():
    room = request.form["room"]
    print("New order:", room)
    msg = String()
    msg.data = room
    pub.publish(msg)
    # Go back to the first page, so a refresh does not send the order again.
    return redirect("/")

def main():
    # 0.0.0.0 lets other devices in the network, such as the phone, open the page.
    app.run(host= "0.0.0.0", port=5000)
