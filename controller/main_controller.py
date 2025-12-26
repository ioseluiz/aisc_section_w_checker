from PyQt5.QtWidgets import QMessageBox, QFileDialog
from model.data_handler import DataHandler
from model.calculator import AISCCalculator
from utils.pdf_exporter import export_to_pdf
import os

class MainController:
    def __init__(self, view):
        self.view = view
        self.calculator = AISCCalculator()
        self.last_report = "" # Almacena el reporte actual
        
        # Cargar datos
        csv_path = os.path.join(os.getcwd(), 'data', 'w_sections_aisc.csv')
        try:
            self.data_handler = DataHandler(csv_path)
            self.load_sections()
        except Exception as e:
            self.view.result_display.setText(f"Error crítico cargando CSV: {e}")
        
        # Conectar señales
        self.view.btn_calc.clicked.connect(self.perform_calculation)
        self.view.btn_pdf.clicked.connect(self.export_report)

    def load_sections(self):
        sections = self.data_handler.get_all_sections()
        self.view.combo_section.addItems(sections)

    def perform_calculation(self):
        inputs = self.view.get_inputs()
        if inputs is None:
            QMessageBox.warning(self.view, "Datos Inválidos", "Por favor revise que todos los campos numéricos estén llenos correctamente.")
            return

        section_label = inputs['section']
        
        # --- CORRECCIÓN AQUÍ ---
        # Usamos findText() que devuelve -1 si no encuentra el texto.
        # Esto es mucho más rápido y seguro que intentar acceder al modelo interno.
        if not section_label or self.view.combo_section.findText(section_label) == -1:
             QMessageBox.warning(self.view, "Error", "Seleccione un perfil válido de la lista.")
             return

        section_props = self.data_handler.get_section_properties(section_label)
        
        # Realizar cálculo
        report_html, ratio = self.calculator.check_design(section_props, inputs)
        
        self.last_report = report_html
        self.view.show_results(report_html)

    def export_report(self):
        if not self.last_report:
            QMessageBox.warning(self.view, "Aviso", "Primero debe realizar un cálculo para generar el reporte.")
            return
            
        # Opcional: Permitir al usuario elegir dónde guardar
        filename, _ = QFileDialog.getSaveFileName(self.view, "Guardar Reporte PDF", "Memoria_Calculo.pdf", "PDF Files (*.pdf)")
        
        if filename:
            path = export_to_pdf(self.last_report, filename)
            if path:
                QMessageBox.information(self.view, "Exportación Exitosa", f"El reporte se guardó correctamente en:\n{path}")
            else:
                QMessageBox.critical(self.view, "Error", "No se pudo generar el archivo PDF.")