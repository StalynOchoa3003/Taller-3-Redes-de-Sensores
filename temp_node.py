import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Float32
from influxdb import InfluxDBClient # Librería que acabas de instalar con apt

class TempConverterAndDBNode(Node):
    def __init__(self):
        super().__init__('temp_converter_node')
        
        # 1. Suscriptor estándar (Escucha los bits del ESP32 en el tópico 'serial')
        self.subscription = self.create_subscription(
            String, 
            'serial', 
            self.serial_callback, 
            10)
        
        # 2. Publicador estándar (Publica la temperatura calculada en el tópico 'temp')
        self.publisher_ = self.create_publisher(Float32, 'temp', 10)

        # 3. Conexión a la Base de Datos (InfluxDB)
        try:
            # Conecta al contenedor llamado 'db_sensores' (asegúrate de que ese contenedor esté corriendo)
            self.db_client = InfluxDBClient(host='db_sensores', port=8086)
            self.db_client.create_database('proyecto_iot')
            self.db_client.switch_database('proyecto_iot')
            self.get_logger().info('Conectado a InfluxDB exitosamente.')
            self.db_activa = True # Bandera para saber si podemos guardar datos
        except Exception as e:
            self.get_logger().error(f'Advertencia: No se pudo conectar a InfluxDB: {e}')
            self.db_activa = False # Permite que el nodo no "muera" si la BD falla

    def serial_callback(self, msg):
        try:
            # Extraemos el valor del ESP32
            valor_cuantizado = int(msg.data)
            
            # --- CÁLCULO MATEMÁTICO ---
            voltaje = valor_cuantizado * (3.3 / 4095.0)
            temperatura = (voltaje - 0.5) * 100.0 
            
            # --- PUBLICACIÓN EN ROS 2 ---
            temp_msg = Float32()
            temp_msg.data = float(temperatura)
            self.publisher_.publish(temp_msg)
            
            # --- GUARDADO EN BASE DE DATOS (INFLUXDB) ---
            if self.db_activa:
                json_body = [{
                    "measurement": "temperatura_sensor",
                    "fields": {
                        "valor": float(temperatura)
                    }
                }]
                # Escribimos el punto en la base de datos
                self.db_client.write_points(json_body)
                
            # Mostramos en pantalla para confirmar que ambas cosas salieron bien
            self.get_logger().info(f'Temp: {temperatura:.2f} °C -> [ROS: Ok] [DB: Ok]')
            
        except ValueError:
            self.get_logger().warning(f'Dato no numérico recibido: {msg.data}')
        except Exception as e:
            self.get_logger().error(f'Error al procesar o guardar el dato: {e}')

def main(args=None):
    rclpy.init(args=args)
    node = TempConverterAndDBNode()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()