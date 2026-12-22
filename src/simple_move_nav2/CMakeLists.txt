cmake_minimum_required(VERSION 3.8)
project(simple_move_nav2)

find_package(ament_cmake REQUIRED)

# Install launch files and runtime configuration into the package share
# directory. `ros2 launch` searches this installed directory, not src/.
install(
  DIRECTORY launch config rviz
  DESTINATION share/${PROJECT_NAME}
  PATTERN "__pycache__" EXCLUDE
  PATTERN "*.pyc" EXCLUDE
)

ament_package()
