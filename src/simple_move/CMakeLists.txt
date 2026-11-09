cmake_minimum_required(VERSION 3.8)
project(simple_move)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# Dependencias
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(geometry_msgs REQUIRED)

# Nodo de movimiento
add_executable(easy_move src/easy_move.cpp)

ament_target_dependencies(easy_move
  rclcpp
  geometry_msgs
)

# Instalar ejecutable
install(TARGETS
  easy_move
  DESTINATION lib/${PROJECT_NAME}
)

install(
  DIRECTORY urdf
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
