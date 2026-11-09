# Robot Move – ROS 2 & Gazebo

## 1. Descripción del proyecto

Este proyecto desarrolla un sistema de simulación y control de un robot móvil diferencial utilizando **ROS 2 Humble y Gazebo Classic 11**.

El objetivo inicial es disponer de un robot capaz de desplazarse por un entorno simulado mediante órdenes enviadas desde el teclado. Esta implementación constituye la base para desarrollar posteriormente un sistema de exploración autónoma basado en información y entropía.

Actualmente, el proyecto permite:

- Simular un entorno de 7 × 7 metros.
- Incorporar obstáculos cilíndricos y paredes perimetrales.
- Simular un robot móvil diferencial de dos ruedas motrices.
- Controlar el robot mediante las teclas W, A, S y D.
- Publicar órdenes de movimiento mediante ROS 2.
- Obtener información de odometría.

## 2. Tecnologías utilizadas

| Tecnología | Descripción |
|---|---|
| Ubuntu | Sistema operativo |
| ROS 2 Humble | Middleware robótico |
| Gazebo Classic 11.10.2 | Simulador |
| C++ | Programación del controlador |
| URDF | Descripción del robot |
| SDF | Descripción del entorno |
| Colcon | Sistema de compilación |
| Git | Control de versiones |

## 3. Estructura del proyecto

```text
robot_move/
│
├── worlds/
│   └── escenario_7x7.sdf
│
├── src/
│   └── simple_move/
│       │
│       ├── src/
│       │   └── easy_move.cpp
│       │
│       ├── urdf/
│       │   └── robot.urdf
│       │
│       ├── include/
│       ├── CMakeLists.txt
│       └── package.xml
│
├── .gitignore
├── README.md
│
├── build/
├── install/
└── log/
```

Las carpetas `build`, `install` y `log` son generadas automáticamente por Colcon y no se incluyen en el repositorio.

## 4. Escenario de Gazebo

El entorno de simulación se encuentra definido en `worlds/escenario_7x7.sdf`.

Sus características son:

- Suelo cuadrado de 7 × 7 metros.
- Paredes perimetrales de 1 metro de altura.
- Dos aberturas consecutivas en paredes perpendiculares que forman una salida.
- Dos obstáculos cilíndricos.
- Motor de físicas ODE.
- Gravedad de 9,81 m/s².

Posición de los obstáculos:

| Obstáculo | Coordenada X | Coordenada Y |
|---|---:|---:|
| Columna 1 | -1,25 m | 0,8 m |
| Columna 2 | 1,3 m | -1,1 m |

## 5. Modelo del robot

El robot está descrito mediante el archivo `robot.urdf`.

Se trata de un robot diferencial compuesto por:

- Chasis rectangular de 0,35 × 0,28 metros.
- Dos ruedas motrices independientes.
- Una rueda loca de apoyo.

El control de las ruedas se realiza mediante el plugin:

`libgazebo_ros_diff_drive.so`

Este plugin permite conectar las órdenes de movimiento de ROS 2 con las articulaciones de las ruedas del robot en Gazebo.

Los principales parámetros de movimiento son:

| Parámetro | Valor inicial |
|---|---:|
| Diámetro de rueda | 0,10 m |
| Separación entre ruedas | 0,36 m |
| Frecuencia de actualización | 50 Hz |

## 6. Nodos ROS 2

### 6.1. Nodo easy_move

El nodo `easy_move` está desarrollado en C++ y se encuentra en:

`src/simple_move/src/easy_move.cpp`

Su función es recibir las pulsaciones del teclado y convertirlas en órdenes de movimiento para el robot.

Utiliza las siguientes librerías:

- `rclcpp`: gestión de nodos ROS 2.
- `geometry_msgs/msg/Twist`: mensajes de velocidad.
- `termios.h`: configuración de la terminal.
- `unistd.h`: lectura de teclado.
- `sys/select.h`: detección de pulsaciones.

El nodo crea un publicador:

```cpp
publisher_ = this->create_publisher<geometry_msgs::msg::Twist>(
    "/cmd_vel", 10);
```

Este publicador envía mensajes al tópico `/cmd_vel`.

### 6.2. Control mediante teclado

La correspondencia entre teclas y movimientos es:

| Tecla | Movimiento |
|---|---|
| W | Avanzar |
| S | Retroceder |
| A | Girar a la izquierda |
| D | Girar a la derecha |
| ESPACIO | Detener el robot |
| Q | Finalizar el nodo |

El nodo publica mensajes `Twist` con velocidades lineales y angulares.

Valores iniciales de velocidad:

- Velocidad lineal: 0,3 m/s.
- Velocidad angular: 0,8 rad/s.

El controlador también incorpora una parada automática cuando transcurren más de 600 ms sin recibir nuevas pulsaciones.

### 6.3. Integración con Gazebo

El paquete `gazebo_ros` proporciona la integración entre ROS 2 y Gazebo Classic.

Se utiliza `spawn_entity.py` para introducir el modelo URDF dentro del escenario.

El plugin diferencial recibe las órdenes de movimiento y controla las ruedas del robot.

## 7. Tópicos ROS 2

### /cmd_vel

Es el tópico encargado de transmitir las órdenes de movimiento.

Tipo de mensaje:

`geometry_msgs/msg/Twist`

Se utilizan principalmente dos componentes:

- `linear.x`: velocidad de avance o retroceso.
- `angular.z`: velocidad de giro.

### /odom

Es el tópico encargado de publicar la odometría del robot.

Tipo de mensaje:

`nav_msgs/msg/Odometry`

Contiene información sobre la posición, orientación y velocidad estimadas del robot.

### Esquema de comunicación

```text
          TECLADO
        W / A / S / D
              |
              v
         easy_move
            (C++)
              |
              v
           /cmd_vel
              |
              v
    gazebo_ros_diff_drive
              |
              v
       ROBOT EN GAZEBO
              |
              v
            /odom
```

## 8. Instalación y dependencias

Se necesita tener instalado Ubuntu con ROS 2 Humble y Gazebo Classic 11.

Instalar los paquetes de integración:

```bash
sudo apt update
sudo apt install ros-humble-gazebo-ros-pkgs
```

Clonar el repositorio:

```bash
git clone https://github.com/JuliaMolinaPozo/ros2_gazebo_ws.git
```

Entrar en el workspace:

```bash
cd ros2_gazebo_ws
```

Cargar ROS 2:

```bash
source /opt/ros/humble/setup.bash
```

Compilar:

```bash
colcon build --symlink-install
```

Cargar el workspace:

```bash
source install/setup.bash
```

## 9. Ejecución de la simulación

Se necesitan tres terminales.

### Terminal 1: iniciar Gazebo

```bash
source /opt/ros/humble/setup.bash

ros2 launch gazebo_ros gazebo.launch.py world:=$HOME/robot_move/worlds/escenario_7x7.sdf
```

### Terminal 2: introducir el robot

```bash
source /opt/ros/humble/setup.bash
source ~/robot_move/install/setup.bash

ros2 run gazebo_ros spawn_entity.py \
  -entity simple_robot \
  -file ~/robot_move/src/simple_move/urdf/robot.urdf \
  -x 0 -y 0 -z 0
```

### Terminal 3: ejecutar el controlador

```bash
source /opt/ros/humble/setup.bash
source ~/robot_move/install/setup.bash

ros2 run simple_move easy_move
```

Una vez iniciado el nodo, se pueden utilizar las teclas W, A, S y D para controlar el robot.

**Importante:** si se clona el repositorio con un nombre distinto, hay que adaptar las rutas de los comandos a la carpeta utilizada.

## 10. Publicación manual de velocidades

También es posible controlar el robot directamente desde la terminal mediante ROS 2.

Avanzar:

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.3}, angular: {z: 0.0}}"
```

Retroceder:

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: -0.3}, angular: {z: 0.0}}"
```

Girar a la izquierda:

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.0}, angular: {z: 0.8}}"
```

Girar a la derecha:

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.0}, angular: {z: -0.8}}"
```

Detener el robot:

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.0}, angular: {z: 0.0}}"
```

## 11. Comprobación de tópicos

Consultar los tópicos disponibles:

```bash
ros2 topic list
```

Consultar el tipo de mensaje:

```bash
ros2 topic type /cmd_vel
ros2 topic type /odom
```

Visualizar la odometría:

```bash
ros2 topic echo /odom
```

Consultar la frecuencia de publicación:

```bash
ros2 topic hz /odom
```
---

**Autora:** Julia Molina Pozo

**Proyecto:** Robot móvil diferencial con ROS 2 y Gazebo Classic.