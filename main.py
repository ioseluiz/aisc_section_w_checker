import sys
import os
from PyQt5.QtWidgets import QApplication
from view.main_window import MainWindow
from controller.main_controller import MainController

def main():
    app = QApplication(sys.argv)
    
    # Estilo Fusion para look profesional multiplataforma
    app.setStyle('Fusion')
    
    window = MainWindow()
    controller = MainController(window) # Inyectar vista al controlador
    
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()