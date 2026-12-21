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

ROOMS = {
    "room 1":(-2.02, -1.54),
    "room 2": (0.42, 2.24),
    "room 3": (1.51, 0.01),
    "home" : (0.0, 0.0)
}


rclpy.init()
nav =BasicNavigator()
nav.waitUntilNav2Active()

order = input("which room? ")
names= [n.strip() for n in order.split(",")]

stops = []
for n in names:
    if n in ROOMS:
        stops.append(n)
    else:
        print("we dont have  this rooms:", n)
stops.append("home")
print(stops)

route = [make_pose(nav, *ROOMS[n]) for n in stops]
nav.followWaypoints(route)

while not nav.isTaskComplete():
    fb = nav.getFeedback()
    if fb:
        print(" robot is going to :",stops[fb.current_waypoint], end ="\r")

result = nav.getResult()
if result == TaskResult.SUCCEEDED:
    print("\nDelivery done! ")
else:
    print("\nI faced with problem:" , result)

rclpy.shutdown()











