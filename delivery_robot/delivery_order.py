import math
import os
from ament_index_python.packages import get_package_share_directory
import yaml
import rclpy
from geometry_msgs.msg import PoseStamped
from std_msgs.msg import String
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult

def make_pose(nav, x, y, deg=0.0):
    pose = PoseStamped()
    pose.header.frame_id = "map"
    pose.header.stamp =nav.get_clock().now().to_msg()
    pose.pose.position.x = x
    pose.pose.position.y = y
    half = math.radians(deg) / 2
    pose.pose.orientation.z = math.sin(half)
    pose.pose.orientation.w = math.cos(half)
    return pose


def to_xy(text):
    parts= text.split()
    if len(parts) != 2 :
        return None
    try:
        x = float(parts[0])
        y = float(parts[1])
    except ValueError:
        return None
    return (x, y)

def main():
    path = os.path.join(get_package_share_directory("delivery_robot"), "rooms.yaml")
    with open(path) as f:
        ROOMS = yaml.safe_load(f)

    rclpy.init()
    nav =BasicNavigator()

    orders =[]
    def on_order(msg):
        orders.append(msg.data)
        print("\nNew Order: ", msg.data)

    nav.create_subscription(String, "/delivery_orders", on_order, 10)



    nav.waitUntilNav2Active()


    print("Waiting for orders...")

    while True:
        rclpy.spin_once(nav, timeout_sec=0.5)
        if not orders:
            continue


        order = orders.pop(0)
        if order.strip() == "exit":
            break
 

        names= [n.strip() for n in order.split(",")]

        stops = []
        points= []
        for n in names:
            xy = to_xy(n)
            if xy is not None:
                stops.append(n)
                points.append(xy)
            elif n in ROOMS:
                stops.append(n)
                points.append(ROOMS[n])
            else:
                print("we dont have this rooms:", n)

        if not stops:
            print("Nothing to deliver, try again")
            continue

        stops.append("home")
        points.append(ROOMS["home"])
        print(stops)

        route = [make_pose(nav, *p) for p in points]


        nav.followWaypoints(route)

        while not nav.isTaskComplete():
            fb = nav.getFeedback()
            if fb:
                print(" robot is going to :",stops[fb.current_waypoint].ljust(20), end ="\r")


        result = nav.getResult()
        answer = nav.result_future.result().result
        missed = [stops[m.index] for m in answer.missed_waypoints]

        if missed:
            print("\nCould not reach:", missed)
        elif result == TaskResult.SUCCEEDED:
            print("\nDelivery done! ")
        else:
            print("\nI faced with problem:" , result)



    rclpy.shutdown()

