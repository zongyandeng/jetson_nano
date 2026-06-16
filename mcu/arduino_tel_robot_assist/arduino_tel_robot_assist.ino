/*
  TEL Robot Combat MCU assist example.

  Responsibilities:
  - Parse high-level commands from Jetson Nano.
  - Keep safety decisions on the MCU.
  - Return status lines to Jetson Nano.

  Serial command:
    CMD,target_seen,angle_error,distance_estimate,shoot_ready

  Serial status:
    STAT,armed,rpm,limit_state,battery_voltage,error_code
*/

const unsigned long BAUD_RATE = 115200;
const unsigned long COMMAND_TIMEOUT_MS = 300;
const unsigned long STATUS_INTERVAL_MS = 100;

const int AIM_LEFT_PIN = 5;
const int AIM_RIGHT_PIN = 6;
const int LAUNCH_ENABLE_PIN = 7;
const int LIMIT_SWITCH_PIN = 8;
const int ESTOP_PIN = 9;

struct Command {
  bool targetSeen;
  float angleError;
  float distanceEstimate;
  bool shootReady;
};

Command lastCommand = {false, 0.0, 0.0, false};
unsigned long lastCommandMs = 0;
unsigned long lastStatusMs = 0;

bool armed = false;
int launcherRpm = 0;
int errorCode = 0;

void setup() {
  Serial.begin(BAUD_RATE);
  pinMode(AIM_LEFT_PIN, OUTPUT);
  pinMode(AIM_RIGHT_PIN, OUTPUT);
  pinMode(LAUNCH_ENABLE_PIN, OUTPUT);
  pinMode(LIMIT_SWITCH_PIN, INPUT_PULLUP);
  pinMode(ESTOP_PIN, INPUT_PULLUP);
  enterSafeState(0);
}

void loop() {
  readSerialCommands();
  updateSafety();
  updateOutputs();
  sendStatusPeriodically();
}

void readSerialCommands() {
  static char buffer[80];
  static byte index = 0;

  while (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c == '\n' || c == '\r') {
      if (index > 0) {
        buffer[index] = '\0';
        parseCommand(buffer);
        index = 0;
      }
    } else if (index < sizeof(buffer) - 1) {
      buffer[index++] = c;
    } else {
      index = 0;
      enterSafeState(2);
    }
  }
}

void parseCommand(char *line) {
  char *token = strtok(line, ",");
  if (token == nullptr || strcmp(token, "CMD") != 0) {
    enterSafeState(3);
    return;
  }

  token = strtok(nullptr, ",");
  if (token == nullptr) {
    enterSafeState(3);
    return;
  }
  lastCommand.targetSeen = atoi(token) == 1;

  token = strtok(nullptr, ",");
  if (token == nullptr) {
    enterSafeState(3);
    return;
  }
  lastCommand.angleError = atof(token);

  token = strtok(nullptr, ",");
  if (token == nullptr) {
    enterSafeState(3);
    return;
  }
  lastCommand.distanceEstimate = atof(token);

  token = strtok(nullptr, ",");
  if (token == nullptr) {
    enterSafeState(3);
    return;
  }
  lastCommand.shootReady = atoi(token) == 1;

  lastCommandMs = millis();
  errorCode = 0;
}

void updateSafety() {
  if (millis() - lastCommandMs > COMMAND_TIMEOUT_MS) {
    enterSafeState(1);
    return;
  }

  if (digitalRead(ESTOP_PIN) == LOW) {
    enterSafeState(4);
    return;
  }

  if (digitalRead(LIMIT_SWITCH_PIN) == LOW) {
    enterSafeState(5);
    return;
  }

  armed = true;
}

void updateOutputs() {
  if (!armed) {
    digitalWrite(AIM_LEFT_PIN, LOW);
    digitalWrite(AIM_RIGHT_PIN, LOW);
    digitalWrite(LAUNCH_ENABLE_PIN, LOW);
    launcherRpm = 0;
    return;
  }

  const float deadbandDeg = 1.0;
  digitalWrite(AIM_LEFT_PIN, lastCommand.targetSeen && lastCommand.angleError < -deadbandDeg ? HIGH : LOW);
  digitalWrite(AIM_RIGHT_PIN, lastCommand.targetSeen && lastCommand.angleError > deadbandDeg ? HIGH : LOW);

  bool allowLaunch = lastCommand.targetSeen && lastCommand.shootReady;
  digitalWrite(LAUNCH_ENABLE_PIN, allowLaunch ? HIGH : LOW);
  launcherRpm = allowLaunch ? 3200 : 0;
}

void sendStatusPeriodically() {
  if (millis() - lastStatusMs < STATUS_INTERVAL_MS) {
    return;
  }
  lastStatusMs = millis();

  Serial.print("STAT,");
  Serial.print(armed ? 1 : 0);
  Serial.print(",");
  Serial.print(launcherRpm);
  Serial.print(",");
  Serial.print(digitalRead(LIMIT_SWITCH_PIN) == LOW ? 1 : 0);
  Serial.print(",");
  Serial.print(readBatteryVoltage(), 1);
  Serial.print(",");
  Serial.println(errorCode);
}

void enterSafeState(int code) {
  armed = false;
  launcherRpm = 0;
  errorCode = code;
  digitalWrite(AIM_LEFT_PIN, LOW);
  digitalWrite(AIM_RIGHT_PIN, LOW);
  digitalWrite(LAUNCH_ENABLE_PIN, LOW);
}

float readBatteryVoltage() {
  // Replace with a real voltage divider measurement before competition use.
  return 12.0;
}

