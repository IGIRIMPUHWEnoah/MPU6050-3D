#include <Wire.h>
#include <MPU6050.h>

MPU6050 mpu;
int16_t ax, ay, az, gx, gy, gz;
float pitch, roll, yaw;

void setup() {
  Wire.begin();
  Serial.begin(115200);
  mpu.initialize();
  delay(1000);
}

void loop() {
  mpu.getMotion6(&ax, &ay, &az, &gx, &gy, &gz);
  
  pitch = atan2(ay, sqrt(ax * ax + az * az)) * 180 / PI;
  roll = atan2(-ax, sqrt(ay * ay + az * az)) * 180 / PI;
  yaw = 0; 
  
  Serial.print(pitch);
  Serial.print(",");
  Serial.print(roll);
  Serial.print(",");
  Serial.println(yaw);
  
  delay(50);
}