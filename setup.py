from setuptools import find_packages, setup

package_name = 'delivery_robot'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        # rooms.yaml is installed too, so the program can find it from any folder.
        ('share/' + package_name, ['package.xml', 'rooms.yaml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='ali',
    maintainer_email='115081327+Asobhani33@users.noreply.github.com',
    description='Indoor delivery robot: drives to rooms with Nav2, orders come from a ROS topic or a phone page',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },

    entry_points={
        # Names for: ros2 run delivery_robot <name>
        'console_scripts': [
            'delivery_order = delivery_robot.delivery_order:main',
            'phone_page = delivery_robot.phone_page:main',
        ],
    },
)
