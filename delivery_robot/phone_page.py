from flask import Flask, redirect,  request
import rclpy
from std_msgs.msg import String

app = Flask(__name__)

rclpy.init()
node =rclpy.create_node("phone_page")
pub = node.create_publisher(String, "/delivery_orders", 10)


PAGE = """
<h1>Delivery robot</h1>
<form action="/order" method="post">
  <button name="room" value="room 1">Room 1</button>
  <button name="room" value="room 2">Room 2</button>
  <button name="room" value="room 3">Room 3</button>
  <button name="room" value="room 4">Room 4</button>
</form>
"""
@app.route("/")
def home():
    return PAGE


@app.route("/order", methods=["post"])
def order():
    room = request.form["room"]
    print("New order:", room)
    msg = String()
    msg.data = room
    pub.publish(msg)
    return redirect("/")

def main():
    app.run(host= "0.0.0.0", port=5000)
