/*
  Authors: Yaman Alsaady, Ihno Meyer

  ESP32 firmware for the Delta Robot end effector.

  Suction cup: rotation servo, two 3/2-way valves and an MPX5100 pressure
  sensor for a two-point vacuum control.
  Gripper (optional, instead of the suction cup): gripper servo and rotation
  servo.

  Serial protocol (115200 baud), one line per command:
    "<gripper> <rotation> <reserved> <vacuum>\n"
  gripper, rotation: servo angles 0..180
  reserved:          ignored
  vacuum:            0 = off, 1 = on, 2 = drop; any other value switches off
*/

#include <Arduino.h>
#include <ESP32Servo.h>

#include "hardware_config.h"

// Vacuum control thresholds in kPa
constexpr float PRESSURE_THRESH_LOW = 80.0;
constexpr float PRESSURE_THRESH_HIGH = 150.0;

// Time valve 1 stays open after the vacuum is reached, to keep low pressure
constexpr unsigned long HOLD_TIME_MS = 50;
// Duration of the release pulse when dropping a part
constexpr unsigned long DROP_TIME_MS = 500;

// If the valves switch more often than this, the control loop is replaced
// by permanent suction until the next OFF command.
constexpr unsigned long MAX_SWITCHING_FREQ_HZ = 2;
constexpr unsigned long SWITCHING_CHECK_INTERVAL_MS = 2000;
constexpr unsigned int MAX_ALLOWED_SWITCHES =
    SWITCHING_CHECK_INTERVAL_MS * MAX_SWITCHING_FREQ_HZ / 1000;

// Serial vacuum commands
constexpr int CMD_OFF = 0;
constexpr int CMD_ON = 1;
constexpr int CMD_DROP = 2;

// Internal vacuum states
enum VacuumState { OFF, CONTROL_LOOP_ON, CONTROL_LOOP_OFF, DROP };

Servo gripper;
Servo rotation;

VacuumState vacuum_state = OFF;
unsigned long valve_time = 0;        // start of the hold or drop phase
unsigned long switching_window = 0;  // start of the current switching check
unsigned int switching_operations = 0;
bool last_action = false;            // true while the valves are open

void set_valves(bool valve_1, bool valve_2) {
  digitalWrite(EE_VALVE_1_PIN, valve_1 ? HIGH : LOW);
  digitalWrite(EE_VALVE_2_PIN, valve_2 ? HIGH : LOW);
}

void setup() {
  Serial.begin(115200);

  pinMode(EE_VALVE_1_PIN, OUTPUT);
  pinMode(EE_VALVE_2_PIN, OUTPUT);
  set_valves(false, false);

  gripper.attach(EE_GRIPPER_SERVO_PIN, 500, 2500);
  rotation.attach(EE_ROTATION_SERVO_PIN, 500, 2500);

  valve_time = millis();
  switching_window = millis();
}

void loop() {
  while (Serial.available() > 0) {
    int gripper_angle = Serial.parseInt();
    int rotation_angle = Serial.parseInt();
    Serial.parseInt();  // reserved field
    int vacuum_cmd = Serial.parseInt();

    if (Serial.read() == '\n') {
      gripper.write(constrain(gripper_angle, 0, 180));
      rotation.write(constrain(rotation_angle, 0, 180));
      handle_vacuum_command(vacuum_cmd);
    }
  }

  update_vacuum();
}

void handle_vacuum_command(int cmd) {
  switch (cmd) {
    case CMD_ON:
      // Stay in permanent suction if the control loop was switched off
      // because of too frequent switching.
      if (vacuum_state != CONTROL_LOOP_OFF) {
        vacuum_state = CONTROL_LOOP_ON;
      }
      set_valves(true, true);
      valve_time = millis();
      Serial.println("On");
      break;

    case CMD_DROP:
      vacuum_state = DROP;
      set_valves(false, true);
      valve_time = millis();
      Serial.println("Drop");
      break;

    default:  // CMD_OFF or unknown command
      vacuum_state = OFF;
      set_valves(false, false);
      Serial.println("Off");
  }
}

void update_vacuum() {
  switch (vacuum_state) {
    case CONTROL_LOOP_ON:
      control_loop();
      break;
    case CONTROL_LOOP_OFF:
      set_valves(true, true);
      break;
    case DROP:
      drop();
      break;
    default:
      break;
  }
}

float read_pressure_kpa() {
  // 12-bit ADC scaled to the sensor's 0 V to 5 V output
  const float voltage = (float(analogRead(EE_PRESSURE_PIN)) * 5.0) / 4095.0;
  // Transfer function from the MPX5100 datasheet (page 6)
  return (voltage + 0.04) / 0.009;
}

void control_loop() {
  const float pressure = read_pressure_kpa();

  if (pressure < PRESSURE_THRESH_LOW) {
    set_valves(true, true);
    if (!last_action) {
      switching_operations += 1;
    }
    last_action = true;
  }

  if (pressure > PRESSURE_THRESH_HIGH) {
    digitalWrite(EE_VALVE_2_PIN, LOW);
    if (millis() - valve_time > HOLD_TIME_MS) {
      digitalWrite(EE_VALVE_1_PIN, LOW);
      valve_time = millis();
    }
    if (last_action) {
      switching_operations += 1;
    }
    last_action = false;
  }

  if (millis() - switching_window > SWITCHING_CHECK_INTERVAL_MS) {
    switching_window = millis();
    if (switching_operations > MAX_ALLOWED_SWITCHES) {
      vacuum_state = CONTROL_LOOP_OFF;
    }
    switching_operations = 0;
  }
}

void drop() {
  if (millis() - valve_time > DROP_TIME_MS) {
    digitalWrite(EE_VALVE_2_PIN, LOW);
    valve_time = millis();
    vacuum_state = OFF;
    Serial.println("Off after Drop");
  }
}
