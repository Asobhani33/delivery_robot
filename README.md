# Delivery robot

A small indoor robot that delivers things to rooms. You press a room button on your phone, and the robot drives there by itself and comes back home.

I am learning programming and robotics from scratch, and this is my learning project. It started in a simulator in December 2026 and is now moving to a real robot.

**What is different here:** I used the open-source [linorobot2](https://github.com/linorobot/linorobot2) project as a guide and as the base for the simulator, the navigation setup and the board firmware. linorobot2 is a general robot base that can map a place and drive around it. This project has its own goal, delivery, and adds what that needs: named rooms, orders with several stops, a queue for new orders, a report of missed stops, and a phone page.

**Where it is now:** the full delivery works in simulation. On the real robot, the motors, wheel sensors and motion sensor work and the wheels are calibrated. Driving it from ROS is the next step.

## How it works

```mermaid
flowchart LR
    phone[Phone page] --> topic["/delivery_orders"]
    terminal[Terminal] --> topic
    topic --> order[delivery_order.py]
    rooms[(rooms.yaml)] --> order
    order --> nav[Nav2 navigation]
    map[(Map)] --> nav
    nav --> cmd["/cmd_vel"]
    cmd --> robot["Robot: simulator now, real robot next"]
    robot -- "laser and wheel data" --> nav
```

1. An order such as `room 1, room 2` arrives on the ROS topic `/delivery_orders`.
2. `delivery_order.py` looks up each room in `rooms.yaml` and adds `home` at the end.
3. Nav2 plans a path on the map, avoids obstacles and sends speed commands to the robot.
4. The program reports whether the delivery is done, or which stops it could not reach.

An order can also contain a one-time position in meters, for example `room 2, 1.2 -0.5`. Orders that arrive while the robot is driving wait in a queue.

![Map with the rooms](docs/map.png)

*The simulated world, mapped by the robot. Short lines show which way the robot should face in a room.*

## The story so far

| Date (2026) | Step |
|---|---|
| Dec 8 | Drove the simulated robot by keyboard and made the first map with SLAM |
| Dec 17 | First autonomous driving with Nav2, and a cleaner map |
| Dec 18 | First Python script that sends the robot along a fixed route |
| Dec 21 | Orders typed as room names or as one-time positions; the project moved to GitHub |
| Dec 23 | Several orders in a row, rooms moved to `rooms.yaml`, and the script became a ROS 2 package |
| Dec 24 | A heading for each room, and a report of missed stops |
| Dec 26 | Orders from a ROS topic, and the first version of the phone page |
| Dec 27 | Phone page finished; started on the real robot |
| Dec 28 | First motor movement and wheel calibration; main firmware put on the board |

### What went wrong, and what I learned

- **The first map was smeared.** I was driving and turning too fast. Slow, short moves with small pauses gave a clean map.
- **Nav2 did not start.** Its settings file was written for a different ROS version. Reading the log showed the exact setting that failed.
- **The robot often could not reach home.** Home was only 31 cm from a pillar, too tight for the robot. I moved it to an open spot.
- **The laser did not match the map.** I had restarted Nav2 but not the simulator, so the robot started in the wrong place. Now I restart both together.
- **The real wheels turned backward.** Nothing was broken; two settings in the firmware config fixed it.

## What is in this repository

| File | What it does |
|---|---|
| `delivery_robot/delivery_order.py` | Main program: takes orders and drives the route |
| `delivery_robot/phone_page.py` | Web page with one button per room |
| `rooms.yaml` | Position and heading of each room |
| `maps/` | Map of the simulated world |
| `package.xml`, `setup.py` | ROS 2 package files |

## Run it in simulation

You need Ubuntu with ROS 2 Jazzy, Nav2 and [linorobot2](https://github.com/linorobot/linorobot2) (branch `jazzy`), which provides the simulated robot. The commands expect this repository in `~/delivery_ws/src/delivery_robot`.

**Build** (again after every change, also in `rooms.yaml`):

```bash
cd ~/delivery_ws
rosdep install --from-paths src --ignore-src -y
colcon build --packages-select delivery_robot
```

Then use one terminal for each part. In every new terminal, first run:

```bash
source ~/delivery_ws/install/setup.bash
```

**1. Simulator**

```bash
ros2 launch linorobot2_gazebo gazebo.launch.py spawn_x:=0.5 gui:=false
```

**2. Navigation**

```bash
ros2 launch linorobot2_navigation navigation.launch.py map:=$HOME/delivery_ws/src/delivery_robot/maps/clean_map2.yaml sim:=true rviz:=true
```

Before sending an order, check in RViz that the laser lines lie on the walls. If not, set the position with **2D Pose Estimate**.

**3. Delivery program**

```bash
ros2 run delivery_robot delivery_order
```

**4. Send an order** from the terminal:

```bash
ros2 topic pub --once /delivery_orders std_msgs/msg/String "{data: 'room 1, room 2'}"
```

Send `exit` the same way to stop the program.

**Or use the phone page:**

```bash
ros2 run delivery_robot phone_page
```

Open `http://<laptop IP>:5000` on a phone in the same Wi-Fi. On Windows with WSL, port 5000 must also be forwarded to Ubuntu and allowed in the firewall. The page has no password, so use it only on a home network.

## The real robot

| Part | Used here |
|---|---|
| Controller board | Waveshare General Driver for Robots (ESP32, motor driver and motion sensor) |
| Motors | 2 x WHEELTEC MG513, 12 V, 1:28 gearbox, with encoders |
| Power | 12 V battery through a DCP3512 power board |
| Computer | Laptop over USB for now |
| Lidar | Not chosen yet |

The board runs [linorobot2_hardware](https://github.com/linorobot/linorobot2_hardware) (branch `jazzy`, environment `gendrv`). These are the values I measured and set in `config/custom/gendrv_config.h`:

| Setting | Value | How I got it |
|---|---|---|
| `MOTOR1_INV`, `MOTOR2_INV` | `true` | Both wheels turned backward in the motor test |
| `COUNTS_PER_REV1`, `COUNTS_PER_REV2` | `728` | Turned a wheel 5 times by hand and counted |
| `MOTOR_MAX_RPM` | `340` | Full speed with the wheels in the air |
| `WHEEL_DIAMETER` | `0.055` m | Ruler |
| `LR_WHEELS_DISTANCE` | `0.155` m | Ruler, middle to middle |

Top speed is about 1.0 m/s with the wheels in the air.

## What is next

- [x] Delivery in simulation, with orders from a phone
- [x] Motors, encoders and motion sensor tested on the real robot
- [x] Wheel calibration
- [x] Main firmware on the board
- [ ] Connect the board to ROS with the micro-ROS agent
- [ ] Check the direction of the motion sensor
- [ ] Drive the real robot with the keyboard
- [ ] Choose and add a lidar
- [ ] Map a real room and deliver there
