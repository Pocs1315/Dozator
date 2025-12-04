//Количество шагов для одной капли
int Cap = 60;
int Flag = 1;
// Константы подключения
const int STEP_PIN = 3;
const int DIR_PIN = 2;
const int ENABLE_PIN = 4;

// Параметры двигателя и механики
const int STEPS_PER_REV = 3200;  // Шагов на оборот для NEMA17
const float DEGREES_PER_STEP = 360.0 / STEPS_PER_REV;
const float SCREW_PITCH = 2;  // Шаг резьбы шпильки в мм
const float MM_PER_STEP = SCREW_PITCH / STEPS_PER_REV;
int speedRPM = 60;           // Скорость вращения (RPM)
void setup() {
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
  pinMode(ENABLE_PIN, OUTPUT);
  digitalWrite(ENABLE_PIN, LOW);
  digitalWrite(5, HIGH);
  digitalWrite(6, HIGH);
  digitalWrite(7, HIGH);
  Serial.begin(9600);
}

void loop() {
  if (Serial.available() > 0){
    String command = Serial.readStringUntil('\n');
    read_command(command);
  }

}
void read_command(String command){
  command.trim();
  char cmd = command.charAt(0);
  String value = "";
  if (command.length() > 1) {
      value = command.substring(1);
  }

  switch(cmd){
    case 'H': print_Help(); break; //Вывод всех команд
    case 'D': Drop(); break; //Выдавить одну каплю
    case 'P': Potoc(); break; //Выдавить 10 капель
    case 'R': Rev(); break; //Забро воды
    case '1': Desctop_command(value.toFloat()); break; //Считывание команд отправленых с помощью приложения
    default: Serial.println("Неизвестная команда. Введите 'H' для помощи.");
  }
}
void print_Help() {
  Serial.println("\nОбщие команды:");
  Serial.println("D: Выдавить одну каплю");
  Serial.println("P: Выдавить 10 капель");
  Serial.println("R: Оьратный ход на (30 капель)");
  Serial.println("H: Показать все комманды");
  Serial.println("=====================================");
}

void move (int steps, int Flag){
  
  float stepsPerSecond = (speedRPM * STEPS_PER_REV) / 60.0;
  int delayBetweenSteps = (1000000 / stepsPerSecond) / 2;
  bool clockwise = (Flag < 0);
  digitalWrite(DIR_PIN, clockwise ? HIGH : LOW);

  for (long i = 0; i < steps; i++) {
    digitalWrite(STEP_PIN, HIGH);
    delayMicroseconds(delayBetweenSteps);
    digitalWrite(STEP_PIN, LOW);
    delayMicroseconds(delayBetweenSteps);
  }
}

void Drop(){
  long steps = Cap;
  move(steps, Flag);
  Serial.println("Drop");
}

void Potoc(){
  long steps = Cap * 5;
  
  move(steps, Flag);
  Serial.println("Potoc");
}

void Rev(){
  Flag = -1;
  speedRPM = speedRPM * 10;
  long steps = Cap * 30;
  move(steps, Flag);
  speedRPM = speedRPM / 10;
  Flag = 1;
  Serial.println("Rev");
}

void Desctop_command(float command){

}
