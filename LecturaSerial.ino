// Usamos un pin del canal ADC1, seguro para usar junto con Wi-Fi
const int pinPotenciometro = 34; 

// El voltaje máximo en el ESP32 es 3.3V, no 5V
const float voltajeReferencia = 3.3; 

void setup() {
  // Los ESP32 suelen comunicarse más rápido, 115200 es el estándar
  Serial.begin(115200);
  delay(1000);
  analogReadResolution(12);
}

void loop() {
  // 1. Cuantización: Ahora el valor irá de 0 a 4095 (12 bits)
  int valorCuantizado = analogRead(pinPotenciometro);
  Serial.println(valorCuantizado);
  delay(100); 
}