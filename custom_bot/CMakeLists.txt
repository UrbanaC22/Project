cmake_minimum_required(VERSION 3.8)

project(custom_bot)

find_package(ament_cmake REQUIRED)

install(DIRECTORY
  config
  launch
  maps
  meshes
  urdf
  world
  DESTINATION share/${PROJECT_NAME}/
)

install(PROGRAMS
  scripts/cmd_vel_relay.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()