from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'respeaker_ros2'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'utils'), glob('utils/*')),
        (os.path.join('share', package_name, 'launch'), glob('launch/*py'))
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='root',
    maintainer_email='gds2011@libero.it',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            "respeaker_node = respeaker_ros2.respeaker_node:main",
            "audio_conversion_node = respeaker_ros2.mapping_data_node:main"
        ],
    },
)
