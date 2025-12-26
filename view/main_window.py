from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QLineEdit, QGroupBox, 
                             QFormLayout, QTextEdit, QFrame)
from PyQt5.QtCore import Qt
import datetime
from view.custom_widgets import ExtendedComboBox

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AISC 360-16 | Verificador de Perfiles W")
        self.resize(1150, 800)
        self.apply_styles()
        
        # --- ESTRUCTURA PRINCIPAL ---
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout Raíz (Vertical): Contenido Arriba + Footer Abajo
        root_layout = QVBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        
        # --- ÁREA DE CONTENIDO (Inputs + Resultados) ---
        content_widget = QWidget()
        content_layout = QHBoxLayout(content_widget)
        content_layout.setContentsMargins(20, 20, 20, 20)
        content_layout.setSpacing(25)
        
        # [PANEL IZQUIERDO - INPUTS]
        input_panel = QWidget()
        input_panel.setObjectName("InputPanel")
        input_layout = QVBoxLayout(input_panel)
        input_panel.setFixedWidth(400) # Un poco más ancho para comodidad
        
        # 1. Selector de Sección
        self.combo_section = ExtendedComboBox()
        self.combo_section.setMinimumHeight(35)
        
        grp_section = QGroupBox("1. SELECCIÓN DE PERFIL")
        grp_sec_layout = QVBoxLayout()
        lbl_hint = QLabel("Escriba para filtrar (ej. 'W14')")
        lbl_hint.setObjectName("HintLabel")
        grp_sec_layout.addWidget(lbl_hint)
        grp_sec_layout.addWidget(self.combo_section)
        grp_section.setLayout(grp_sec_layout)
        
        # 2. Propiedades Material
        grp_props = QGroupBox("2. MATERIAL Y GEOMETRÍA")
        form_props = QFormLayout()
        form_props.setSpacing(12)
        
        self.in_fy = QLineEdit("50")
        self.in_L = QLineEdit("15")
        self.in_Lb = QLineEdit("15")
        self.in_K = QLineEdit("1.0")
        
        form_props.addRow("Fy (ksi):", self.in_fy)
        form_props.addRow("Longitud L (ft):", self.in_L)
        form_props.addRow("Long. No Arriostrada Lb (ft):", self.in_Lb)
        form_props.addRow("Factor K:", self.in_K)
        grp_props.setLayout(form_props)
        
        # 3. Cargas
        grp_loads = QGroupBox("3. CARGAS DE DISEÑO (LRFD)")
        form_loads = QFormLayout()
        form_loads.setSpacing(12)
        
        self.in_Pu = QLineEdit("100")
        self.in_Mu = QLineEdit("50")
        self.in_Vu = QLineEdit("10")
        
        form_loads.addRow("Carga Axial Pu (kips):", self.in_Pu)
        form_loads.addRow("Momento Mu (kip-ft):", self.in_Mu)
        form_loads.addRow("Cortante Vu (kips):", self.in_Vu)
        grp_loads.setLayout(form_loads)
        
        # 4. Botones
        btn_layout = QHBoxLayout()
        self.btn_calc = QPushButton("CALCULAR VERIFICACIÓN")
        self.btn_calc.setObjectName("BtnCalc")
        self.btn_calc.setCursor(Qt.PointingHandCursor)
        
        self.btn_pdf = QPushButton("PDF")
        self.btn_pdf.setObjectName("BtnPdf")
        self.btn_pdf.setCursor(Qt.PointingHandCursor)
        self.btn_pdf.setFixedWidth(80) # Botón PDF más compacto
        
        btn_layout.addWidget(self.btn_calc)
        btn_layout.addWidget(self.btn_pdf)
        
        # Agregar widgets al panel izquierdo
        input_layout.addWidget(grp_section)
        input_layout.addSpacing(10)
        input_layout.addWidget(grp_props)
        input_layout.addSpacing(10)
        input_layout.addWidget(grp_loads)
        input_layout.addSpacing(25)
        input_layout.addLayout(btn_layout)
        input_layout.addStretch()
        
        # [PANEL DERECHO - RESULTADOS]
        self.result_display = QTextEdit()
        self.result_display.setReadOnly(True)
        self.result_display.setObjectName("ResultDisplay")
        
        # Unir paneles
        content_layout.addWidget(input_panel)
        content_layout.addWidget(self.result_display)
        
        # --- FOOTER (Copyright) ---
        current_year = datetime.datetime.now().year
        footer_widget = QFrame()
        footer_widget.setObjectName("Footer")
        footer_layout = QHBoxLayout(footer_widget)
        footer_layout.setContentsMargins(10, 5, 10, 5)
        
        lbl_copyright = QLabel(f"© {current_year} Ing. Jose Luis Muñoz")
        lbl_copyright.setStyleSheet("font-weight: bold; color: #555;")
        
        lbl_app_name = QLabel("AISC 360-16 Steel Verifier v1.0")
        lbl_app_name.setStyleSheet("color: #777;")

        footer_layout.addWidget(lbl_copyright)
        footer_layout.addStretch() # Empuja el siguiente elemento a la derecha
        footer_layout.addWidget(lbl_app_name)

        # Agregar todo al layout raíz
        root_layout.addWidget(content_widget)
        root_layout.addWidget(footer_widget)

    def get_inputs(self):
        try:
            return {
                'section': self.combo_section.currentText(),
                'Fy': float(self.in_fy.text()),
                'L': float(self.in_L.text()),
                'Lb': float(self.in_Lb.text()),
                'K': float(self.in_K.text()),
                'Pu': float(self.in_Pu.text()),
                'Mu': float(self.in_Mu.text()),
                'Vu': float(self.in_Vu.text())
            }
        except ValueError:
            return None

    def show_results(self, html_text):
        self.result_display.setHtml(html_text)

    def apply_styles(self):
        style_sheet = """
        QMainWindow {
            background-color: #f4f6f9;
        }
        /* Paneles y Grupos */
        QGroupBox {
            font-weight: bold;
            border: 1px solid #dcdcdc;
            border-radius: 8px;
            margin-top: 12px;
            background-color: white;
            padding-top: 20px;
            font-size: 13px;
            color: #2c3e50;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            subcontrol-position: top left;
            padding: 0 5px;
            left: 15px;
            background-color: #f4f6f9; 
            color: #2980b9;
        }
        /* Inputs */
        QLineEdit {
            border: 1px solid #bdc3c7;
            border-radius: 4px;
            padding: 8px;
            background-color: #fafafa;
            font-size: 13px;
            selection-background-color: #3498db;
        }
        QLineEdit:focus {
            border: 2px solid #3498db;
            background-color: #ffffff;
        }
        QComboBox {
            border: 1px solid #bdc3c7;
            border-radius: 4px;
            padding: 8px;
            background-color: #ffffff;
            font-size: 13px;
        }
        /* Botones */
        QPushButton#BtnCalc {
            background-color: #2980b9;
            color: white;
            border-radius: 6px;
            padding: 12px;
            font-size: 14px;
            font-weight: bold;
            border: none;
        }
        QPushButton#BtnCalc:hover { background-color: #3498db; }
        QPushButton#BtnCalc:pressed { background-color: #1f618d; }
        
        QPushButton#BtnPdf {
            background-color: #27ae60;
            color: white;
            border-radius: 6px;
            padding: 12px;
            font-size: 13px;
            font-weight: bold;
            border: none;
        }
        QPushButton#BtnPdf:hover { background-color: #2ecc71; }
        
        /* Etiquetas */
        QLabel { color: #34495e; font-weight: 500; }
        QLabel#HintLabel { color: #95a5a6; font-size: 11px; font-style: italic; font-weight: normal;}
        
        /* Resultados */
        QTextEdit#ResultDisplay {
            border: 1px solid #dcdcdc;
            border-radius: 8px;
            background-color: #ffffff;
            padding: 15px;
        }
        
        /* Footer */
        QFrame#Footer {
            background-color: #e0e0e0;
            border-top: 1px solid #ccc;
        }
        """
        self.setStyleSheet(style_sheet)