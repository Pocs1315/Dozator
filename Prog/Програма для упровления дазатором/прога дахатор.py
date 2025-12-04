import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, 
                               QHBoxLayout, QWidget, QPushButton, 
                               QComboBox, QTextEdit, QLabel, 
                               QMessageBox, QGroupBox)
from PySide6.QtSerialPort import QSerialPort, QSerialPortInfo
from PySide6.QtCore import QIODevice

class SimpleSerialApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.serial = QSerialPort()
        self.command_buttons = []  # Храним ссылки на кнопки
        self.init_ui()
        self.refresh_ports()
        self.serial.readyRead.connect(self.read_data)
        
    def init_ui(self):
        self.setWindowTitle("Simple Serial Controller")
        self.setGeometry(100, 100, 500, 400)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Port selection
        port_layout = QHBoxLayout()
        port_layout.addWidget(QLabel("COM порт:"))
        
        self.port_combo = QComboBox()
        port_layout.addWidget(self.port_combo)
        
        self.refresh_btn = QPushButton("Обновить")
        self.refresh_btn.clicked.connect(self.refresh_ports)
        port_layout.addWidget(self.refresh_btn)
        
        self.connect_btn = QPushButton("Подключиться")
        self.connect_btn.clicked.connect(self.toggle_connection)
        port_layout.addWidget(self.connect_btn)
        
        layout.addLayout(port_layout)
        
        # Command buttons
        buttons_layout = QHBoxLayout()
        
        commands = [
            ("Включить свет", "LED_ON"),
            ("Выключить свет", "LED_OFF"),
            ("Статус", "STATUS"),
            ("Тест", "TEST"),
        ]
        
        for btn_text, cmd in commands:
            button = QPushButton(btn_text)
            button.clicked.connect(lambda checked, c=cmd: self.send_command(c))
            button.setEnabled(False)
            buttons_layout.addWidget(button)
            self.command_buttons.append(button)  # Сохраняем кнопку в список
        
        layout.addLayout(buttons_layout)
        
        # Custom command
        custom_layout = QHBoxLayout()
        self.custom_input = QTextEdit()
        self.custom_input.setMaximumHeight(40)
        custom_layout.addWidget(self.custom_input)
        
        self.send_custom_btn = QPushButton("Отправить")
        self.send_custom_btn.clicked.connect(self.send_custom)
        self.send_custom_btn.setEnabled(False)
        custom_layout.addWidget(self.send_custom_btn)
        
        layout.addLayout(custom_layout)
        
        # Log
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        layout.addWidget(self.log_text)
        
        # Status
        self.statusBar().showMessage("Не подключено")
        
    def refresh_ports(self):
        self.port_combo.clear()
        ports = QSerialPortInfo.availablePorts()
        for port in ports:
            self.port_combo.addItem(port.portName())
        
        if not ports:
            self.port_combo.addItem("COM порты не найдены")
        
    def toggle_connection(self):
        if self.serial.isOpen():
            self.disconnect_serial()
        else:
            self.connect_serial()
    
    def connect_serial(self):
        port_name = self.port_combo.currentText()
        
        if not port_name or "не найдены" in port_name:
            QMessageBox.warning(self, "Ошибка", "Выберите COM порт!")
            return
            
        self.serial.setPortName(port_name)
        self.serial.setBaudRate(QSerialPort.Baud9600)
        self.serial.setDataBits(QSerialPort.Data8)
        self.serial.setParity(QSerialPort.NoParity)
        self.serial.setStopBits(QSerialPort.OneStop)
        self.serial.setFlowControl(QSerialPort.NoFlowControl)
        
        if self.serial.open(QIODevice.ReadWrite):
            self.connect_btn.setText("Отключиться")
            self.statusBar().showMessage(f"Подключено к {port_name}")
            self.log_text.append(f"Подключено к {port_name}")
            
            # Enable buttons - используем сохраненный список
            for button in self.command_buttons:
                button.setEnabled(True)
            self.send_custom_btn.setEnabled(True)
        else:
            QMessageBox.critical(self, "Ошибка", "Не удалось открыть порт!")
    
    def disconnect_serial(self):
        if self.serial.isOpen():
            self.serial.close()
        self.connect_btn.setText("Подключиться")
        self.statusBar().showMessage("Не подключено")
        self.log_text.append("Отключено")
        
        # Disable buttons - используем сохраненный список
        for button in self.command_buttons:
            button.setEnabled(False)
        self.send_custom_btn.setEnabled(False)
    
    def send_command(self, command):
        if self.serial.isOpen():
            data = command + '\n'
            self.serial.write(data.encode())
            self.log_text.append(f"Отправлено: {command}")
    
    def send_custom(self):
        command = self.custom_input.toPlainText().strip()
        if command and self.serial.isOpen():
            data = command + '\n'
            self.serial.write(data.encode())
            self.log_text.append(f"Отправлено: {command}")
            self.custom_input.clear()
    
    def read_data(self):
        if self.serial.canReadLine():
            data = self.serial.readLine().data().decode().strip()
            self.log_text.append(f"Получено: {data}")
    
    def closeEvent(self, event):
        if self.serial.isOpen():
            self.serial.close()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SimpleSerialApp()
    window.show()
    sys.exit(app.exec())