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

La arquitectura está organizada en dos paquetes principales:

- `simple_move`: modelo del robot y control manual mediante teclado.
- `simple_move_nav2`: configuración y lanzamiento del sistema de navegación autónoma.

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
│       │   └── nav2_params.yaml
│       │
│       ├── launch/
│       │   └── navigation.launch.py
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
| `robot.urdf` | Define la estructura física del robot y sus sensores. |
| `easy_move.cpp` | Implementa el control manual mediante teclado. |
| `nav2_params.yaml` | Contiene los parámetros de navegación. |
| `navigation.launch.py` | Inicia los componentes de Nav2. |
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

### 5.2. Sensor LiDAR de 180°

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

El árbol de transformaciones empleado es:

```text
map
 └── odom
      └── base_footprint
           ├── base_link
           │    ├── caster_wheel
           │    └── laser_link
           ├── left_wheel
           └── right_wheel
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

Por otra parte, el plugin diferencial proporciona la transformación dinámica entre `odom` y `base_footprint`.

SLAM Toolbox se encarga de proporcionar la relación entre `map` y `odom`.

---

## 8. Construcción del mapa mediante SLAM Toolbox

Se ha incorporado **SLAM Toolbox** para construir un mapa del entorno mientras el robot se desplaza.

SLAM significa *Simultaneous Localization and Mapping*. Su objetivo es estimar la posición del robot y construir simultáneamente una representación del entorno a partir de las medidas de los sensores.

En este proyecto se utiliza el modo de funcionamiento `online_async`.

### 8.1. Funcionamiento

SLAM Toolbox utiliza principalmente:

- `/scan`: información del sensor LiDAR.
- `/odom`: estimación del movimiento del robot.
- TF: transformaciones entre los sistemas de referencia.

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

Para iniciar la construcción del mapa:

```bash
ros2 launch slam_toolbox online_async_launch.py use_sim_time:=true
```

El parámetro `use_sim_time:=true` permite que SLAM Toolbox utilice el reloj de simulación de Gazebo en lugar del reloj del sistema operativo.

Una vez iniciado, el mapa se actualiza conforme el robot se desplaza y el sensor LiDAR detecta el entorno.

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

La configuración utiliza un radio de robot de 0,23 metros.

### 9.3. Archivo de lanzamiento

El archivo:

`src/simple_move_nav2/launch/navigation.launch.py`

se encarga de iniciar la navegación mediante el archivo oficial:

`nav2_bringup/launch/navigation_launch.py`

Para ello, obtiene la ruta de `nav2_params.yaml` y la proporciona a Nav2 junto con los parámetros de simulación y activación automática de los nodos.

Es importante señalar que este lanzamiento inicia Nav2, pero no inicia Gazebo, SLAM Toolbox ni el nodo `robot_state_publisher`. Estos componentes se ejecutan por separado.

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
| `/cmd_vel` | `geometry_msgs/msg/Twist` | Órdenes de velocidad del robot. |
| `/odom` | `nav_msgs/msg/Odometry` | Odometría del robot. |
| `/scan` | `sensor_msgs/msg/LaserScan` | Lecturas del sensor LiDAR. |
| `/map` | `nav_msgs/msg/OccupancyGrid` | Mapa de ocupación generado por SLAM. |
| `/goal_pose` | `geometry_msgs/msg/PoseStamped` | Objetivo de navegación enviado desde RViz2. |
| `/plan` | `nav_msgs/msg/Path` | Trayectoria global calculada. |
| `/local_plan` | `nav_msgs/msg/Path` | Trayectoria local del controlador. |

### 10.1. Esquema general de comunicación

```text
                    GAZEBO
                       |
          +------------+------------+
          |                         |
          v                         v
       /odom                      /scan
          |                         |
          |                         |
          +------------+------------+
                       |
                       v
                 SLAM TOOLBOX
                       |
                       v
                     /map
                       |
                       v
                    NAV2
                       |
             +---------+---------+
             |                   |
             v                   v
        PLANIFICADOR          CONTROLADOR
             |                   |
             v                   v
          /plan               /cmd_vel
                                 |
                                 v
                         ROBOT EN GAZEBO
```

El control manual y la navegación autónoma utilizan el mismo tópico `/cmd_vel`. Por tanto, no deben ejecutarse simultáneamente, ya que ambos intentarían controlar el movimiento del robot.

---

## 11. Instalación y dependencias

Se necesita disponer de Ubuntu, ROS 2 Humble y Gazebo Classic 11.

Las principales dependencias utilizadas son:

```bash
sudo apt update

sudo apt install ros-humble-gazebo-ros-pkgs

sudo apt install ros-humble-robot-state-publisher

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

## 12. Ejecución de la simulación completa

Para ejecutar el sistema de navegación autónoma se necesitan varias terminales. Los componentes deben iniciarse en el orden indicado.

### Terminal 1: iniciar Gazebo

```bash
source /opt/ros/humble/setup.bash

ros2 launch gazebo_ros gazebo.launch.py world:=$HOME/robot_move/worlds/escenario_7x7.sdf
```

Este comando inicia Gazebo Classic y carga el escenario definido en el archivo SDF.

### Terminal 2: iniciar robot_state_publisher

```bash
source /opt/ros/humble/setup.bash
source ~/robot_move/install/setup.bash

ros2 run robot_state_publisher robot_state_publisher --ros-args \
  -p use_sim_time:=true \
  -p robot_description:="$(cat ~/robot_move/src/simple_move/urdf/robot.urdf)"
```

Este nodo recibe la descripción URDF del robot y publica las transformaciones entre sus diferentes enlaces.

Debe permanecer ejecutándose.

### Terminal 3: introducir el robot en Gazebo

```bash
source /opt/ros/humble/setup.bash
source ~/robot_move/install/setup.bash

ros2 run gazebo_ros spawn_entity.py \
  -entity simple_robot \
  -file ~/robot_move/src/simple_move/urdf/robot.urdf \
  -x 0 -y 0 -z 0
```

Este comando introduce el modelo del robot en el escenario.

### Terminal 4: iniciar SLAM Toolbox

```bash
source /opt/ros/humble/setup.bash
source ~/robot_move/install/setup.bash

ros2 launch slam_toolbox online_async_launch.py use_sim_time:=true
```

Este nodo comienza a procesar las lecturas del LiDAR y la odometría para construir el mapa en tiempo real.

### Terminal 5: iniciar Nav2

```bash
source /opt/ros/humble/setup.bash
source ~/robot_move/install/setup.bash

ros2 launch simple_move_nav2 navigation.launch.py
```

Este comando inicia los componentes de navegación autónoma y activa sus nodos mediante el gestor del ciclo de vida.

### Terminal 6: iniciar RViz2

```bash
source /opt/ros/humble/setup.bash
source ~/robot_move/install/setup.bash

rviz2 -d ~/robot_move/src/simple_move_nav2/rviz/nav2.rviz
```

En RViz2 se puede visualizar el mapa, el robot y el LiDAR. Una vez que el sistema esté activo, se puede seleccionar un objetivo utilizando la herramienta `2D Goal Pose`.

**Importante:** Gazebo, `robot_state_publisher`, SLAM Toolbox y Nav2 deben permanecer activos durante la navegación.

Si el workspace se encuentra en una carpeta diferente, hay que adaptar las rutas utilizadas en los comandos.

---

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
ros2 topic type /odom
ros2 topic type /scan
ros2 topic type /map
```

Visualizar la odometría:

```bash
ros2 topic echo /odom
```

Consultar la frecuencia de publicación de la odometría:

```bash
ros2 topic hz /odom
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

Se han realizado las siguientes comprobaciones del sistema:

1. Carga correcta del escenario de 7 × 7 metros en Gazebo Classic.
2. Inserción del robot diferencial en el entorno.
3. Control manual del robot mediante teclado.
4. Publicación y recepción de órdenes de velocidad en `/cmd_vel`.
5. Publicación de odometría en `/odom`.
6. Funcionamiento del sensor LiDAR y publicación de lecturas en `/scan`.
7. Construcción progresiva del mapa mediante SLAM Toolbox.
8. Visualización del mapa y del robot en RViz2.
9. Activación de los servidores de navegación de Nav2.
10. Envío de objetivos mediante `2D Goal Pose`.
11. Planificación de trayectorias y desplazamiento autónomo.
12. Evitación de obstáculos durante la navegación.

Las pruebas de navegación han permitido comprobar que el robot puede alcanzar objetivos seleccionados sobre el mapa y evitar obstáculos detectados por el sensor frontal.

---

## 17. Autora

**Autora:** Julia Molina Pozo

**Proyecto:** Robot móvil diferencial con ROS 2 Humble, Gazebo Classic, SLAM Toolbox y Nav2.