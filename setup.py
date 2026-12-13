from glob import glob

from setuptools import find_packages, setup

package_name = 'click_control'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/urdf', glob('urdf/*.urdf')),
        ('share/' + package_name + '/rviz', glob('rviz/*.rviz')),
        ('share/' + package_name + '/meshes/bases', glob('meshes/bases/*.stl')),
        ('share/' + package_name + '/meshes/sensors', glob('meshes/sensors/*.stl')),
        ('share/' + package_name + '/meshes/wheels', glob('meshes/wheels/*.stl')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='norbikowaty, prograista',
    maintainer_email='norbikowaty@wp.pl',
    description='Sterowanie TurtleBot3 kliknieciem w oknie z obrazem z kamery (przod/tyl).',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'click_control_node = click_control.click_control_node:main',
        ],
    },
)
