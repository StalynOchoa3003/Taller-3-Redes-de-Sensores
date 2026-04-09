import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32

class TempMonitorNode(Node):
    def __init__(self):
        super().__init__('temp_monitor_node')
        
        # Suscriptor: Escucha exclusivamente el tópico 'temp'
        self.subscription = self.create_subscription(Float32,'temp',self.temp_callback,10)
        self.subscription

        self.get_logger().info('Monitor de temperatura iniciado. Esperando datos...')

    def temp_callback(self, msg):
        temperatura = msg.data
        self.get_logger().info(f'Temperatura actual: {temperatura:.2f} °C')

def main(args=None):
    rclpy.init(args=args)
    node = TempMonitorNode()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()