/*
  Tomato Sorting System - ESP32 Sorter Controller
  
  This sketch runs on the ESP32. It listens for commands over the USB Serial port:
  - 'A' -> Good Tomato (Rotate servo to Basket A position)
  - 'B' -> Bad Tomato  (Rotate servo to Basket B position)
  
  Wiring Diagram:
  - ESP32 GPIO 18 (PWM) -> Servo Signal Pin (Orange/Yellow)
  - ESP32 5V/VBUS       -> Servo VCC (Red) - Use external power if servo draws too much current!
  - ESP32 GND           -> Servo GND (Brown/Black)
*/

#include <ESP32Servo.h>

// Servo pin definition
const int SERVO_PIN = 18; 

Servo sortingServo;

// Predefined angles (change based on physical setup)
const int ANGLE_DEFAULT = 90; // Center position (neutral)
const int ANGLE_BASKET_A = 45; // Basket A (Good tomatoes)
const int ANGLE_BASKET_B = 135; // Basket B (Bad tomatoes)

const int DEBOUNCE_DELAY = 1000; // Time (ms) to keep servo in position before returning

void setup() {
  // Start serial communication at 115200 bps
  Serial.begin(115200);
  
  // Attach the servo motor to the designated pin
  sortingServo.attach(SERVO_PIN);
  
  // Set servo to initial default (neutral) position
  sortingServo.write(ANGLE_DEFAULT);
  
  Serial.println("ESP32 Tomato Sorter Ready. Send 'A' for Basket A, 'B' for Basket B.");
}

void loop() {
  // Check if serial data is available
  if (Serial.available() > 0) {
    char cmd = Serial.read();
    
    // Process matching command
    if (cmd == 'A' || cmd == 'a') {
      Serial.println("Command Received: Good Tomato -> Rotating to Basket A");
      sortingServo.write(ANGLE_BASKET_A);
      delay(DEBOUNCE_DELAY);
      sortingServo.write(ANGLE_DEFAULT);
      Serial.println("Returned to neutral position.");
    }
    else if (cmd == 'B' || cmd == 'b') {
      Serial.println("Command Received: Bad Tomato -> Rotating to Basket B");
      sortingServo.write(ANGLE_BASKET_B);
      delay(DEBOUNCE_DELAY);
      sortingServo.write(ANGLE_DEFAULT);
      Serial.println("Returned to neutral position.");
    }
  }
}
