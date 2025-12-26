from PyQt5.QtGui import QTextDocument, QPageSize
from PyQt5.QtPrintSupport import QPrinter
from PyQt5.QtCore import QSizeF
import os
import datetime

def export_to_pdf(html_content, filename="Reporte_Calculo_AISC.pdf"):
    """
    Genera un PDF vectorial con firma de Copyright.
    """
    try:
        # 1. Configurar la Impresora (Modo ScreenResolution para fuentes correctas)
        printer = QPrinter(QPrinter.ScreenResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(filename)
        printer.setPageSize(QPageSize(QPageSize.Letter))
        printer.setPageMargins(15, 15, 15, 15, QPrinter.Millimeter)

        # 2. Configurar el Documento
        doc = QTextDocument()
        page_rect = printer.pageRect(QPrinter.Point)
        doc.setPageSize(QSizeF(page_rect.width(), page_rect.height()))

        # Obtener año actual para el copyright
        year = datetime.datetime.now().year

        # 3. Estilos y Contenido HTML
        styled_html = f"""
        <html>
        <head>
            <style>
                body {{ 
                    font-family: Arial, Helvetica, sans-serif; 
                    font-size: 11pt;
                    color: #333;
                }}
                h1 {{ color: #2c3e50; font-size: 16pt; text-align: center; margin-bottom: 5px; }}
                h2 {{ color: #7f8c8d; font-size: 12pt; text-align: center; margin-top: 0; margin-bottom: 20px; }}
                h3 {{ 
                    color: #2980b9; 
                    font-size: 12pt; 
                    margin-top: 20px; 
                    border-bottom: 1px solid #2980b9; 
                    padding-bottom: 5px;
                }}
                table {{ 
                    width: 100%; 
                    border-collapse: collapse; 
                    margin-top: 10px;
                    margin-bottom: 15px;
                    font-size: 10pt; 
                }}
                th {{ 
                    background-color: #f0f2f5; 
                    color: #333;
                    font-weight: bold;
                    padding: 8px;
                    border: 1px solid #ccc;
                    text-align: left;
                }}
                td {{ 
                    padding: 6px 8px; 
                    border: 1px solid #ccc; 
                    color: #444;
                }}
                .footer {{
                    text-align: center; 
                    font-size: 9pt; 
                    color: #7f8c8d; 
                    border-top: 2px solid #eee; 
                    padding-top: 15px; 
                    margin-top: 30px;
                }}
            </style>
        </head>
        <body>
            <h1>MEMORIA DE CÁLCULO</h1>
            <h2>Verificación de Perfil W (AISC 360-16)</h2>
            
            {html_content}
            
            <br>
            
            <div class="footer">
                <b>&copy; {year} Ing. Jose Luis Muñoz</b><br>
                <span style="font-size: 8pt; color: #bdc3c7;">Generado por: AISC W-Verifier Desktop App</span>
            </div>
        </body>
        </html>
        """
        
        doc.setHtml(styled_html)
        
        # 4. Imprimir
        doc.print_(printer)
        
        return os.path.abspath(filename)

    except Exception as e:
        print(f"Error exportando PDF: {e}")
        return None