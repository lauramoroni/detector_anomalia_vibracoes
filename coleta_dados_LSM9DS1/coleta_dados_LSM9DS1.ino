#include <Arduino_LSM9DS1.h>

float offsetX = 0.0, offsetY = 0.0, offsetZ = 0.0;
const int NUM_AMOSTRAS = 200;
unsigned long tempoInicio = 0;

void setup() {
  Serial.begin(115200);
  while (!Serial);

  if (!IMU.begin()) {
    Serial.println("Falha ao inicializar o LSM9DS1!");
    while (1);
  }

  calibrarAcelerometro();

  // Marca o instante zero da coleta e envia o cabeçalho
  tempoInicio = millis();
  Serial.println("tempo_ms,x,y,z");
}

void loop() {
  float x, y, z;

  if (IMU.accelerationAvailable()) {
    IMU.readAcceleration(x, y, z);
    unsigned long tempoMs = millis() - tempoInicio;

    x -= offsetX;
    y -= offsetY;
    z -= offsetZ;

    Serial.print(tempoMs);
    Serial.print(",");
    Serial.print(x, 4);
    Serial.print(",");
    Serial.print(y, 4);
    Serial.print(",");
    Serial.println(z, 4);
  }
}

void calibrarAcelerometro() {
  Serial.println("Calibrando... Mantenha o sensor parado.");
  delay(1000);

  float somaX = 0.0, somaY = 0.0, somaZ = 0.0;
  float x, y, z;
  int coletadas = 0;

  while (coletadas < NUM_AMOSTRAS) {
    if (IMU.accelerationAvailable()) {
      IMU.readAcceleration(x, y, z);
      somaX += x;
      somaY += y;
      somaZ += z;
      coletadas++;
      delay(5);
    }
  }

  offsetX = somaX / NUM_AMOSTRAS;
  offsetY = somaY / NUM_AMOSTRAS;
  offsetZ = (somaZ / NUM_AMOSTRAS) - 1.0;

  Serial.println("Calibracao concluida!");
}