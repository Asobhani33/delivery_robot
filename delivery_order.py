import rclpy
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult

def make_pose(nav, x, y):
    pose = PoseStamped()
    pose.header.frame_id = "map"
    pose.header.stamp =nav.get_clock().now().to_msg()
    pose.pose.position.x = x
    pose.pose.position.y = y
    pose.pose.orientation.w = 1.0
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


ROOMS = {
    "room 1":(-2.02, -1.54),
    "room 2": (0.42, 2.24),
    "room 3": (1.51, 0.01),
    "home" : (0.0, 0.0)
}

rclpy.init()
nav =BasicNavigator()
nav.waitUntilNav2Active()

while True:
    order = input("which room? ")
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
    if result == TaskResult.SUCCEEDED:
        print("\nDelivery done! ")
    else:
        print("\nI faced with problem:" , result)

rclpy.shutdown()

