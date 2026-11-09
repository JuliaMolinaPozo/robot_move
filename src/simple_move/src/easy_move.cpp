#include <chrono>
#include <memory>
#include <iostream>

#include <termios.h>
#include <unistd.h>
#include <sys/select.h>

#include "rclcpp/rclcpp.hpp"
#include "geometry_msgs/msg/twist.hpp"

using namespace std::chrono_literals;

class EasyMove : public rclcpp::Node
{
public:

    EasyMove() : Node("easy_move")
    {
        publisher_ = this->create_publisher<geometry_msgs::msg::Twist>(
            "/cmd_vel", 10);

        RCLCPP_INFO(this->get_logger(),
                    "Control del robot iniciado");
    }

    void move(char key)
    {
        switch (key)
        {
            case 'w':
            case 'W':
                msg_.linear.x = 0.3;
                msg_.angular.z = 0.0;
                break;

            case 's':
            case 'S':
                msg_.linear.x = -0.3;
                msg_.angular.z = 0.0;
                break;

            case 'a':
            case 'A':
                msg_.linear.x = 0.0;
                msg_.angular.z = 0.8;
                break;

            case 'd':
            case 'D':
                msg_.linear.x = 0.0;
                msg_.angular.z = -0.8;
                break;

            case ' ':
                stop();
                break;

            default:
                break;
        }
    }

    void publish_velocity()
    {
        publisher_->publish(msg_);
    }

    void stop()
    {
        msg_ = geometry_msgs::msg::Twist();
        publisher_->publish(msg_);
    }

private:

    rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr publisher_;

    geometry_msgs::msg::Twist msg_;
};


int main(int argc, char **argv)
{
    rclcpp::init(argc, argv);

    auto node = std::make_shared<EasyMove>();

    // Guardar configuracion original del terminal

    struct termios old_terminal;
    struct termios new_terminal;

    if (tcgetattr(STDIN_FILENO, &old_terminal) == -1)
    {
        RCLCPP_ERROR(node->get_logger(),
                     "No se puede acceder al terminal");

        rclcpp::shutdown();
        return 1;
    }

    new_terminal = old_terminal;

    // Desactivar modo canonico y mostrar caracteres

    new_terminal.c_lflag &= ~(ICANON | ECHO);

    tcsetattr(STDIN_FILENO, TCSANOW, &new_terminal);

    std::cout << "\n";
    std::cout << "=============================\n";
    std::cout << "       CONTROL ROBOT         \n";
    std::cout << "=============================\n";
    std::cout << " W : Avanzar\n";
    std::cout << " S : Retroceder\n";
    std::cout << " A : Girar izquierda\n";
    std::cout << " D : Girar derecha\n";
    std::cout << " ESPACIO : Parar\n";
    std::cout << " Q : Salir\n";
    std::cout << "=============================\n";

    rclcpp::Rate rate(20);

    bool running = true;

    auto last_key_time = std::chrono::steady_clock::now();

    while (rclcpp::ok() && running)
    {
        fd_set set;

        FD_ZERO(&set);
        FD_SET(STDIN_FILENO, &set);

        timeval timeout;

        timeout.tv_sec = 0;
        timeout.tv_usec = 20000;

        int result = select(
            STDIN_FILENO + 1,
            &set,
            NULL,
            NULL,
            &timeout
        );

        if (result > 0)
        {
            char key;

            if (read(STDIN_FILENO, &key, 1) == 1)
            {
                if (key == 'q' || key == 'Q')
                {
                    running = false;
                }
                else
                {
                    node->move(key);

                    last_key_time =
                        std::chrono::steady_clock::now();
                }
            }
        }

        // Parar si dejamos de recibir pulsaciones

        auto now = std::chrono::steady_clock::now();

        auto elapsed =
            std::chrono::duration_cast<std::chrono::milliseconds>(
                now - last_key_time
            ).count();

        if (elapsed > 600)
        {
            node->stop();
        }
        else
        {
            node->publish_velocity();
        }

        rclcpp::spin_some(node);

        rate.sleep();
    }

    // Detener el robot

    node->stop();

    // Restaurar el terminal

    tcsetattr(STDIN_FILENO, TCSANOW, &old_terminal);

    rclcpp::shutdown();

    return 0;
}