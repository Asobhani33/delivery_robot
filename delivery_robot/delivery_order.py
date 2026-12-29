"""Delivery program: takes orders from a ROS topic and drives the robot to the rooms.

1. Read the room positions from rooms.yaml.
2. Wait until Nav2 (the navigation system) is ready.
3. Wait for an order on /delivery_orders, for example "room 1, room 2".
4. Turn the order into a list of goals, with "home" as the last one.
5. Let Nav2 drive the route, then report the stops it could not reach.
6. Go back to step 3. The order "exit" ends the program.
"""
import math
import os
from ament_index_python.packages import get_package_share_directory
import yaml
import rclpy
from geometry_msgs.msg import PoseStamped
from std_msgs.msg import String
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult

def make_pose(nav, x, y, deg=0.0):
    """Build a Nav2 goal: position in meters, heading in degrees, on the map."""
    pose = PoseStamped()
    pose.header.frame_id = "map"
    pose.header.stamp =nav.get_clock().now().to_msg()
    pose.pose.position.x = x
    pose.pose.position.y = y
    # ROS stores a heading as a quaternion. For a robot on a flat floor
    # only z and w are needed, and both use half of the angle.
    half = math.radians(deg) / 2
    pose.pose.orientation.z = math.sin(half)
    pose.pose.orientation.w = math.cos(half)
    return pose


def to_xy(text):
    """Turn "1.2 -0.5" into (1.2, -0.5). Return None if it is not two numbers."""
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
    # The installed copy of rooms.yaml is read, so rebuild with colcon after editing it.
    path = os.path.join(get_package_share_directory("delivery_robot"), "rooms.yaml")
    with open(path) as f:
        ROOMS = yaml.safe_load(f)

    rclpy.init()
    nav =BasicNavigator()    # our remote control for Nav2

    # Orders wait here. A new order that arrives while driving is added to the end.
    orders =[]
    # ROS calls this function every time a message arrives on /delivery_orders.
    def on_order(msg):
        orders.append(msg.data)
        print("\nNew Order: ", msg.data)

    nav.create_subscription(String, "/delivery_orders", on_order, 10)



    # Blocks until Nav2 is running and the robot knows where it is on the map.
    nav.waitUntilNav2Active()


    print("Waiting for orders...")

    while True:
        # Check for new messages for up to half a second.
        rclpy.spin_once(nav, timeout_sec=0.5)
        if not orders:
            continue


        order = orders.pop(0)    # oldest order first
        if order.strip() == "exit":
            break
 

        names= [n.strip() for n in order.split(",")]

        # Two lists in the same order: stops has the names, points has the positions.
        stops = []
        points= []
        for n in names:
            # An item is either a one-time position ("1.2 -0.5") or a room name.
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

        # Every delivery ends at home.
        stops.append("home")
        points.append(ROOMS["home"])
        print(stops)

        # *p unpacks [x, y] or [x, y, deg] into separate arguments.
        route = [make_pose(nav, *p) for p in points]


        nav.followWaypoints(route)

        while not nav.isTaskComplete():
            fb = nav.getFeedback()
            if fb:
                # ljust pads the name with spaces, so a longer old name is fully overwritten.
                print(" robot is going to :",stops[fb.current_waypoint].ljust(20), end ="\r")


        result = nav.getResult()
        # Nav2 can report success even when it skipped a stop,
        # so check the missed stops before the result.
        answer = nav.result_future.result().result
        missed = [stops[m.index] for m in answer.missed_waypoints]

        if missed:
            print("\nCould not reach:", missed)
        elif result == TaskResult.SUCCEEDED:
            print("\nDelivery done! ")
        else:
            print("\nI faced with problem:" , result)



    rclpy.shutdown()

