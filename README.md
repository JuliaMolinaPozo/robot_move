# Robot Move – ROS 2 & Gazebo

## 1. Descripción del proyecto

Este proyecto desarrolla un sistema de simulación, percepción y navegación autónoma de un robot móvil diferencial utilizando **ROS 2 Humble y Gazebo Classic 11**.

El objetivo inicial es disponer de un robot capaz de desplazarse por un entorno simulado mediante órdenes enviadas desde el teclado. A partir de esta implementación se ha ampliado el sistema incorporando sensores, construcción de mapas y navegación autónoma.

Actualmente, el proyecto permite:

- Simular un entorno de 7 × 7 metros.
- Incorporar obstáculos cilíndricos y paredes perimetrales.
- Simular un robot móvil diferencial de dos ruedas motrices.
- Controlar el robot mediante las teclas W, A, S y D.
- Obtener información de odometría.
- Incorporar un sensor LiDAR frontal de 180°.
- Construir un mapa del entorno en tiempo real mediante SLAM Toolbox.
- Visualizar el mapa, el robot y las lecturas del LiDAR en RViz2.
- Seleccionar objetivos de navegación directamente sobre el mapa.
- Planificar trayectorias y evitar obstáculos mediante Nav2.

La arquitectura está organizada en los siguientes paquetes:

- `simple_move`: implementación inicial del robot diferencial sencillo y su control manual.
- `husky_description`: descripción URDF/Xacro y meshes del Clearpath Husky.
- `husky_control`: configuración del controlador diferencial del Husky.
- `husky_gazebo`: integración del modelo Husky con Gazebo.
- `simple_move_nav2`: lanzamiento de la simulación principal, EKF, SLAM Toolbox y Nav2.

---

## 2. Tecnologías utilizadas

| Tecnología | Descripción |
|---|---|
| Ubuntu | Sistema operativo |
| ROS 2 Humble | Middleware robótico |
| Gazebo Classic 11.10.2 | Simulador |
| C++ | Programación del controlador manual |
| Python | Archivos de lanzamiento |
| URDF | Descripción del robot |
| SDF | Descripción del entorno |
| SLAM Toolbox | Construcción del mapa |
| Nav2 | Navegación autónoma |
| RViz2 | Visualización e interacción |
| Colcon | Sistema de compilación |
| Git | Control de versiones |

---

## 3. Estructura del proyecto

La estructura principal del workspace es:

```text
robot_move/
│
├── worlds/
│   └── escenario_7x7.sdf
│
├── src/
│   │
│   ├── husky_description/
│   ├── husky_control/
│   ├── husky_gazebo/
│   │
│   ├── simple_move/
│   │   ├── src/
│   │   │   └── easy_move.cpp
│   │   │
│   │   ├── urdf/
│   │   │   └── robot.urdf
│   │   │
│   │   ├── include/
│   │   ├── CMakeLists.txt
│   │   └── package.xml
│   │
│   └── simple_move_nav2/
│       ├── config/
│       │   ├── ekf.yaml
│       │   ├── slam.yaml
│       │   └── nav2_params.yaml
│       │
│       ├── launch/
│       │   ├── husky_simulation.launch.py
│       │   ├── navigation.launch.py
│       │   └── robot_move_bringup.launch.py
│       │
│       ├── rviz/
│       │   └── nav2.rviz
│       │
│       ├── include/
│       ├── src/
│       ├── CMakeLists.txt
│       └── package.xml
│
├── .gitignore
└── README.md
```

Las carpetas `build`, `install` y `log` son generadas automáticamente por Colcon durante la compilación y no se incluyen en el repositorio.

### Descripción de los archivos principales

| Archivo | Función |
|---|---|
| `escenario_7x7.sdf` | Define el entorno de simulación. |
| `robot.urdf` | Modelo diferencial sencillo conservado en `simple_move`. |
| `easy_move.cpp` | Implementa el control manual del modelo sencillo. |
| `husky.urdf.xacro` | Define el modelo Husky y el sensor LiDAR. |
| `control.yaml` | Configura el controlador diferencial del Husky. |
| `ekf.yaml` | Configura la fusión de odometría. |
| `slam.yaml` | Configura SLAM Toolbox. |
| `nav2_params.yaml` | Contiene los parámetros de navegación. |
| `robot_move_bringup.launch.py` | Inicia simulación, SLAM y Nav2 en secuencia. |
| `nav2.rviz` | Configura la visualización del sistema en RViz2. |

---

## 4. Escenario de Gazebo

El entorno de simulación se encuentra definido en:

`worlds/escenario_7x7.sdf`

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

El archivo SDF define los modelos geométricos, las dimensiones, las posiciones y las propiedades físicas de los elementos del entorno.

---

## 5. Modelo del robot

El robot está descrito mediante el archivo:

`src/simple_move/urdf/robot.urdf`

Se trata de un robot móvil diferencial compuesto por:

- Chasis rectangular de 0,35 × 0,28 metros.
- Dos ruedas motrices independientes.
- Una rueda loca de apoyo.
- Un sensor LiDAR frontal.

### 5.1. Sistema de locomoción diferencial

El movimiento se consigue mediante dos ruedas motrices independientes. Variando la velocidad de cada rueda se pueden generar movimientos de avance, retroceso y rotación.

La integración entre ROS 2 y Gazebo se realiza mediante el plugin:

`libgazebo_ros_diff_drive.so`

Este plugin se encarga de recibir las velocidades solicitadas y aplicarlas a las articulaciones de las ruedas.

Sus principales parámetros son:

| Parámetro | Valor |
|---|---:|
| Diámetro de rueda | 0,10 m |
| Separación entre ruedas | 0,36 m |
| Frecuencia de actualización | 50 Hz |
| Par máximo | 20 Nm |
| Aceleración máxima de rueda | 5 |

El plugin utiliza los siguientes tópicos:

- Entrada de velocidad: `/cmd_vel`.
- Salida de odometría: `/odom`.

También publica las transformaciones necesarias para relacionar el sistema de referencia de odometría con el robot.

### 5.2. Sensor LiDAR del modelo sencillo

Se ha incorporado un sensor láser frontal mediante un enlace denominado `laser_link`, unido al chasis mediante una articulación fija.

La simulación del sensor se realiza utilizando un sensor de tipo `ray` de Gazebo y el plugin:

`libgazebo_ros_ray_sensor.so`

La configuración principal del sensor es:

| Parámetro | Valor |
|---|---:|
| Campo de visión horizontal | 180° |
| Ángulo mínimo | -90° |
| Ángulo máximo | +90° |
| Número de muestras | 181 |
| Frecuencia | 10 Hz |
| Distancia mínima | 0,12 m |
| Distancia máxima | 8 m |
| Resolución de distancia | 0,01 m |

El sensor proporciona las distancias detectadas en cada dirección mediante mensajes `sensor_msgs/msg/LaserScan`.

Las lecturas se publican en el tópico:

`/scan`

Este tópico es utilizado posteriormente por SLAM Toolbox y Nav2 para construir el mapa y detectar obstáculos.

### 5.3. Modelo Husky utilizado en la simulación principal

La simulación principal utiliza el modelo Clearpath Husky del paquete `husky_description`. Sus dimensiones nominales de chasis son aproximadamente 0,987 × 0,571 m, y el radio de rueda configurado es 0,1651 m.

El controlador diferencial se implementa con `gazebo_ros2_control` y `diff_drive_controller/DiffDriveController`, configurado en `src/husky_control/config/control.yaml`. La separación entre ruedas es 0,5708 m y el radio es 0,1651 m.

El EKF (`robot_localization`) consume `/husky_velocity_controller/odom`, publica `/odometry/filtered` y genera TF `odom → base_link`. El LiDAR de 180° se encuentra en `laser_link` y publica `/scan`.

---

## 6. Nodos ROS 2 y control manual

### 6.1. Nodo `easy_move`

El nodo `easy_move` está desarrollado en C++ y se encuentra en:

`src/simple_move/src/easy_move.cpp`

Su función es recibir las pulsaciones del teclado y convertirlas en órdenes de movimiento para el robot.

Utiliza principalmente las siguientes librerías:

- `rclcpp`: gestión de nodos ROS 2.
- `geometry_msgs/msg/Twist`: mensajes de velocidad.
- `termios.h`: configuración de la terminal.
- `unistd.h`: lectura del teclado.
- `sys/select.h`: detección de pulsaciones.

El nodo crea un publicador para enviar órdenes de velocidad:

```cpp
publisher_ = this->create_publisher<geometry_msgs::msg::Twist>(
    "/cmd_vel", 10);
```

El mensaje `Twist` contiene las velocidades lineales y angulares que se aplicarán al robot.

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

Valores iniciales de velocidad:

- Velocidad lineal: 0,3 m/s.
- Velocidad angular: 0,8 rad/s.

El controlador incorpora una parada automática cuando transcurren más de 600 ms sin recibir nuevas pulsaciones. Esto evita que el robot continúe moviéndose indefinidamente si se deja de interactuar con el teclado.

### 6.3. Integración con Gazebo

El paquete `gazebo_ros` proporciona la integración entre ROS 2 y Gazebo Classic.

El modelo del robot se introduce en el escenario mediante el ejecutable `spawn_entity.py`, que recibe el archivo URDF y crea la entidad correspondiente en Gazebo.

Una vez introducido el robot, el plugin diferencial recibe las órdenes de movimiento publicadas en `/cmd_vel` y controla las ruedas.

---

## 7. Sistema de referencias y transformaciones TF

Para integrar correctamente el robot, el sensor, la odometría, el mapa y Nav2 se utiliza el sistema de transformaciones TF2.

El árbol de transformaciones empleado por el Husky es:

```text
map
 └── odom                 (SLAM Toolbox)
      └── base_link       (EKF)
           ├── base_footprint
           ├── top_plate_link
           │    └── laser_link
           ├── front_left_wheel
           ├── front_right_wheel
           ├── rear_left_wheel
           └── rear_right_wheel
```

Los principales sistemas de referencia son:

| Frame | Función |
|---|---|
| `map` | Referencia global del mapa. |
| `odom` | Referencia de odometría. |
| `base_footprint` | Referencia de posición del robot sobre el suelo. |
| `base_link` | Referencia del chasis. |
| `laser_link` | Referencia del sensor LiDAR. |

El nodo `robot_state_publisher` utiliza la descripción URDF para publicar las transformaciones fijas entre los enlaces del robot.

El EKF (`robot_localization`) publica la transformación dinámica `odom → base_link`.

SLAM Toolbox proporciona la relación `map → odom`. El LiDAR se encuentra en `laser_link`, unido de forma fija a la estructura del Husky.

---

## 8. Construcción del mapa mediante SLAM Toolbox

Se ha incorporado **SLAM Toolbox** para construir un mapa del entorno mientras el robot se desplaza.

SLAM significa *Simultaneous Localization and Mapping*. Su objetivo es estimar la posición del robot y construir simultáneamente una representación del entorno a partir de las medidas de los sensores.

En este proyecto se utiliza el modo de funcionamiento `online_async`.

### 8.1. Funcionamiento

SLAM Toolbox utiliza principalmente:

- `/scan`: información del sensor LiDAR.
- TF `odom → base_link`: movimiento estimado por el EKF a partir de `/husky_velocity_controller/odom`.
- TF `base_link → laser_link`: posición fija del sensor.

SLAM Toolbox utiliza estas transformaciones para asociar cada escaneo a la posición del robot; no necesita suscribirse directamente al tópico `/odom`.

A partir de esta información, el algoritmo estima la posición del robot y actualiza progresivamente el mapa de ocupación.

El mapa se publica en:

`/map`

Tipo de mensaje:

`nav_msgs/msg/OccupancyGrid`

Este mensaje contiene una cuadrícula de ocupación en la que:

- `0` representa una zona libre.
- `100` representa una zona ocupada.
- `-1` representa una zona desconocida.

La resolución del mapa utilizada durante las pruebas es de 0,05 metros por celda.

### 8.2. Ejecución de SLAM Toolbox

SLAM Toolbox se inicia automáticamente desde `navigation.launch.py`, usando `config/slam.yaml` y el reloj de simulación. No se debe ejecutar además `ros2 launch slam_toolbox online_async_launch.py` en otra terminal: eso crea una segunda instancia de SLAM y puede provocar conflictos en `/map` y `map → odom`.

El mapa se actualiza conforme el robot se desplaza y el sensor LiDAR detecta el entorno.

---

## 9. Navegación autónoma mediante Nav2

Se ha incorporado un segundo paquete denominado `simple_move_nav2`, encargado de configurar e iniciar el sistema de navegación autónoma.

Nav2 permite enviar objetivos de navegación al robot, calcular trayectorias y controlar el movimiento teniendo en cuenta los obstáculos detectados por el LiDAR.

A diferencia del control manual, el usuario no necesita indicar continuamente las velocidades del robot. Basta con seleccionar un punto objetivo para que el sistema calcule cómo llegar hasta él.

### 9.1. Arquitectura de Nav2

La navegación se organiza mediante distintos servidores y componentes:

| Componente | Función |
|---|---|
| `planner_server` | Calcula una trayectoria global hasta el objetivo. |
| `controller_server` | Genera las órdenes de velocidad para seguir la trayectoria. |
| `behavior_server` | Ejecuta comportamientos de recuperación, como girar o retroceder. |
| `bt_navigator` | Coordina la navegación mediante árboles de comportamiento. |
| `smoother_server` | Suaviza las trayectorias calculadas. |
| `waypoint_follower` | Permite ejecutar secuencias de puntos de paso. |
| `velocity_smoother` | Suaviza las órdenes de velocidad. |
| `lifecycle_manager_navigation` | Gestiona la activación de los nodos de navegación. |

### 9.2. Configuración de Nav2

Los parámetros de navegación se encuentran en:

`src/simple_move_nav2/config/nav2_params.yaml`

En este archivo se configuran los servidores, los planificadores, los controladores y los mapas de costes.

Los principales elementos son:

**Planificador global**

Se utiliza el plugin NavFn:

`nav2_navfn_planner/NavfnPlanner`

Su función es calcular una trayectoria global desde la posición actual hasta el objetivo, teniendo en cuenta el mapa y las zonas ocupadas.

**Controlador local**

Se utiliza el controlador DWB:

`dwb_core::DWBLocalPlanner`

Este controlador calcula las velocidades necesarias para que el robot siga la trayectoria, considerando los obstáculos detectados y las restricciones de movimiento.

Parámetros principales:

| Parámetro | Valor |
|---|---:|
| Velocidad lineal máxima | 0,20 m/s |
| Velocidad angular máxima | 0,8 rad/s |
| Frecuencia del controlador | 10 Hz |
| Tolerancia de posición del objetivo | 0,20 m |
| Tolerancia angular del objetivo | 0,25 rad |

**Costmaps**

Nav2 utiliza dos mapas de costes:

- `global_costmap`: representa los obstáculos en el entorno global y permite planificar la trayectoria.
- `local_costmap`: representa los obstáculos próximos al robot y permite adaptar el movimiento durante la navegación.

Ambos utilizan las lecturas del tópico `/scan` mediante una capa de obstáculos.

También incorporan una capa de inflación, que amplía las zonas ocupadas alrededor de los obstáculos para mantener una separación respecto a ellos.

La configuración utiliza una huella rectangular aproximada de 1,00 × 0,58 metros, basada en las dimensiones del Husky.

### 9.3. Archivo de lanzamiento

El archivo:

`src/simple_move_nav2/launch/navigation.launch.py`

se encarga de iniciar la navegación mediante el archivo oficial:

`nav2_bringup/launch/navigation_launch.py`

Para ello, obtiene la ruta de `nav2_params.yaml` y la proporciona a Nav2 junto con los parámetros de simulación y activación automática de los nodos.

Este lanzamiento inicia una única instancia de SLAM Toolbox, Nav2 y el relay de velocidades. Gazebo, el robot y el EKF deben estar iniciados previamente mediante `husky_simulation.launch.py`.

### 9.4. Navegación desde RViz2

La configuración de visualización se encuentra en:

`src/simple_move_nav2/rviz/nav2.rviz`

Permite visualizar:

- El mapa generado por SLAM.
- La posición del robot.
- Las lecturas del LiDAR.
- La trayectoria global.
- La trayectoria local.

Para enviar un objetivo se utiliza la herramienta **2D Goal Pose** de RViz2.

El usuario selecciona una posición y una orientación sobre el mapa. Nav2 recibe el objetivo, calcula una trayectoria y genera las órdenes de movimiento necesarias.

Durante las pruebas se ha comprobado que el robot puede desplazarse hasta objetivos seleccionados en RViz2 y evitar obstáculos cilíndricos presentes en el entorno.

**Limitación del sensor:** el LiDAR tiene un campo de visión frontal de 180°. Por tanto, la detección de obstáculos en la parte trasera no está cubierta por este sensor.

---

## 10. Tópicos ROS 2

Los principales tópicos utilizados en el proyecto son:

| Tópico | Tipo de mensaje | Función |
|---|---|---|
| `/cmd_vel` | `geometry_msgs/msg/Twist` | Salida de velocidad de Nav2. |
| `/husky_velocity_controller/cmd_vel_unstamped` | `geometry_msgs/msg/Twist` | Entrada de velocidad del controlador Husky. |
| `/husky_velocity_controller/odom` | `nav_msgs/msg/Odometry` | Odometría publicada por el controlador. |
| `/odometry/filtered` | `nav_msgs/msg/Odometry` | Odometría fusionada por el EKF. |
| `/scan` | `sensor_msgs/msg/LaserScan` | Lecturas del sensor LiDAR. |
| `/map` | `nav_msgs/msg/OccupancyGrid` | Mapa de ocupación generado por SLAM. |

### 10.1. Esquema general de comunicación

```text
                    GAZEBO / HUSKY
                       |
          +------------+-------------+
          |                          |
          v                          v
 husky_velocity_controller/odom     /scan
          |                          |
          v                          |
         EKF                         |
          |                          |
          v                          v
  /odometry/filtered             SLAM TOOLBOX
          |                          |
          +---- TF odom→base_link    +---- TF map→odom
                         |
                         v
                        NAV2
                         |
                      /cmd_vel
                         |
                    topic_tools relay
                         |
                         v
 /husky_velocity_controller/cmd_vel_unstamped
                         |
                         v
                    HUSKY EN GAZEBO
```

El control manual y la navegación autónoma utilizan el mismo tópico `/cmd_vel`. Por tanto, no deben ejecutarse simultáneamente, ya que ambos intentarían controlar el movimiento del robot.

---

## 11. Instalación y dependencias

Se necesita disponer de Ubuntu, ROS 2 Humble y Gazebo Classic 11.

Las principales dependencias utilizadas son:

```bash
sudo apt update

sudo apt install ros-humble-gazebo-ros-pkgs ros-humble-gazebo-ros2-control

sudo apt install ros-humble-ros2-control ros-humble-ros2-controllers

sudo apt install ros-humble-robot-state-publisher ros-humble-xacro

sudo apt install ros-humble-robot-localization ros-humble-topic-tools

sudo apt install ros-humble-slam-toolbox

sudo apt install ros-humble-navigation2 ros-humble-nav2-bringup

sudo apt install ros-humble-rviz2
```

### 11.1. Obtener el proyecto

Clonar el repositorio:

```bash
git clone <URL_DEL_REPOSITORIO>
```

Entrar en el workspace:

```bash
cd robot_move
```

Cargar ROS 2:

```bash
source /opt/ros/humble/setup.bash
```

Compilar los paquetes:

```bash
colcon build --symlink-install
```

Cargar el workspace:

```bash
source install/setup.bash
```

Para las siguientes terminales, será necesario cargar también los entornos de ROS 2 y del workspace.

---

## 12. Ejecución de la simulación completa con Husky

Antes de empezar, detén cualquier ejecución anterior de Gazebo, SLAM Toolbox y Nav2. No mantengas otra instancia de SLAM abierta en una terminal distinta.

### Antes del primer arranque después de sustituir archivos

Los archivos de `launch/` se instalan en `install/` durante la compilación. Después de descomprimir una actualización, recompila el paquete y comprueba que el launch está instalado:

```bash
cd ~/robot_move
source /opt/ros/humble/setup.bash
colcon build --symlink-install --packages-select simple_move_nav2 --cmake-clean-cache
source ~/robot_move/install/setup.bash

ls "$(ros2 pkg prefix simple_move_nav2)/share/simple_move_nav2/launch/"
```

La lista debe incluir `robot_move_bringup.launch.py`, `navigation.launch.py` y `husky_simulation.launch.py`.

### Terminal 1: iniciar todo el sistema

```bash
source /opt/ros/humble/setup.bash
source ~/robot_move/install/setup.bash

ros2 launch simple_move_nav2 robot_move_bringup.launch.py
```

Este lanzamiento realiza la secuencia completa: abre `escenario_7x7.sdf`, inserta el Husky, activa los controladores y el EKF, y después inicia una única instancia de SLAM Toolbox y Nav2. El relay conecta `/cmd_vel` con `/husky_velocity_controller/cmd_vel_unstamped`.

La interfaz gráfica de Gazebo está desactivada por defecto para conservar el tiempo real de simulación. Para activarla, utiliza `gui:=true`.

### Terminal 2: iniciar RViz2

```bash
source /opt/ros/humble/setup.bash
source ~/robot_move/install/setup.bash

rviz2 -d ~/robot_move/src/simple_move_nav2/rviz/nav2.rviz
```

En RViz2 se puede visualizar el mapa, el robot y el LiDAR. Para enviar un objetivo al Husky, utiliza la herramienta `2D Goal Pose`.

**Importante:** no ejecutes `ros2 launch slam_toolbox online_async_launch.py` por separado mientras `robot_move_bringup.launch.py` esté activo. El lanzamiento integrado ya inicia SLAM Toolbox.

## 13. Control manual del robot

También es posible ejecutar únicamente el control manual mediante teclado.

Con Gazebo iniciado y el robot introducido en el escenario, abrir una terminal:

```bash
source /opt/ros/humble/setup.bash
source ~/robot_move/install/setup.bash

ros2 run simple_move easy_move
```

Una vez iniciado el nodo, se pueden utilizar las teclas W, A, S y D.

No se debe ejecutar este controlador al mismo tiempo que Nav2, porque ambos publican órdenes en `/cmd_vel`.

---

## 14. Publicación manual de velocidades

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

---

## 15. Comprobación y depuración de tópicos

Consultar los tópicos disponibles:

```bash
ros2 topic list
```

Consultar el tipo de mensaje:

```bash
ros2 topic type /cmd_vel
ros2 topic type /odometry/filtered
ros2 topic type /scan
ros2 topic type /map
```

Visualizar la odometría filtrada por el EKF:

```bash
ros2 topic echo /odometry/filtered --once
```

Consultar la frecuencia de publicación:

```bash
ros2 topic hz /odometry/filtered
```

Comprobar las lecturas del LiDAR:

```bash
ros2 topic echo /scan
```

Consultar la frecuencia del LiDAR:

```bash
ros2 topic hz /scan
```

Comprobar que SLAM está publicando el mapa:

```bash
ros2 topic echo /map
```

Consultar las transformaciones TF:

```bash
ros2 run tf2_tools view_frames
```

---

## 16. Pruebas realizadas

Comprobaciones confirmadas durante el diagnóstico del Husky:

1. El escenario de Gazebo y el modelo Husky se cargan.
2. El robot se desplaza y gira mediante el controlador diferencial.
3. `/scan` publica el LiDAR de 181 muestras a aproximadamente 10 Hz.
4. El EKF publica `/odometry/filtered` y TF `odom → base_link`.
5. El árbol TF incluye la transformación fija hasta `laser_link`.
6. Nav2 llega a iniciar sus servidores y publica órdenes en `/cmd_vel`.

**Pendiente de validar tras aplicar esta corrección:** que SLAM procese continuamente los escaneos, actualice el mapa y mantenga TF `map → odom`; y que Nav2 complete objetivos evitando obstáculos. No se considera confirmada la navegación autónoma hasta superar esas pruebas.

---

## 17. Autora

**Autora:** Julia Molina Pozo

**Proyecto:** Robot móvil diferencial con ROS 2 Humble, Gazebo Classic, SLAM Toolbox y Nav2.