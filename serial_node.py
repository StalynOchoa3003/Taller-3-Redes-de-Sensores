import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import serial

class SerialSensorNode(Node):
    def __init__(self):
        super().__init__('sensor_node')
        # El tópico se llama serial y tiene un buffer de 10
        self.publisher_ = self.create_publisher(String, 'serial', 10)
        
        # 1. Configuración del puerto serial
        self.puerto = '/dev/ttyUSB0'
        self.baudios = 115200
        try:
            self.serial_conn = serial.Serial(self.puerto, self.baudios, timeout=0.1)
            self.get_logger().info(f'Conectado exitosamente a {self.puerto} a {self.baudios} baudios.')
        except serial.SerialException as e:
            self.get_logger().error(f'Error abriendo el puerto serial: {e}')
            self.serial_conn = None

        self.timer = self.create_timer(0.1, self.publish_data)

    def publish_data(self):
        if self.serial_conn and self.serial_conn.is_open:
            try:
                # Si hay datos esperando en el buffer
                if self.serial_conn.in_waiting > 0:
                    # Leemos la línea, la decodificamos a texto y limpiamos los saltos de línea (\r\n)
                    dato_crudo = self.serial_conn.readline().decode('utf-8').strip()
                    
                    # Si el dato no está vacío, lo publicamos
                    if dato_crudo: 
                        msg = String()
                        msg.data = dato_crudo
                        self.publisher_.publish(msg)
                        self.get_logger().info(f'{msg.data}')
                        
            except Exception as e:
                self.get_logger().warning(f'Error de lectura: {e}')

def main(args=None):
    rclpy.init(args=args)
    node = SerialSensorNode()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # Cerramos el puerto serial al apagar el nodo para liberarlo
        if node.serial_conn and node.serial_conn.is_open:
            node.serial_conn.close()
            node.get_logger().info('Puerto serial cerrado.')
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()