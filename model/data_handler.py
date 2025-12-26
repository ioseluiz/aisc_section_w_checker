import pandas as pd
import os

class DataHandler:
    def __init__(self, csv_path):
        # SOLUCION: Agregamos encoding='cp1252' para leer caracteres especiales de Windows
        try:
            self.df = pd.read_csv(csv_path, encoding='cp1252')
        except UnicodeDecodeError:
            # Si falla, intentamos con 'latin1' que es más permisivo
            self.df = pd.read_csv(csv_path, encoding='latin1')

        # Limpieza básica y conversión de columnas numéricas clave
        # El archivo AISC a veces usa guiones '–' para valores nulos, lo que causa problemas al convertir
        cols_to_numeric = ['A', 'd', 'bf', 'tf', 'tw', 'Ix', 'Zx', 'Sx', 'ry', 'rx', 'J', 'Cw', 'rts', 'ho']
        
        for col in cols_to_numeric:
            # errors='coerce' transformará los textos no numéricos (como guiones) en NaN
            self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
            # Llenamos los NaN con 0.0 para evitar errores matemáticos posteriores
            self.df[col] = self.df[col].fillna(0.0)
        
        # Crear columna combinada para búsqueda segura (asegurando que sea string)
        self.df['Label'] = self.df['AISC_Manual_Label'].astype(str)

    def get_all_sections(self):
        return self.df['Label'].tolist()

    def get_section_properties(self, label):
        # Filtramos y obtenemos la primera coincidencia
        section = self.df[self.df['Label'] == label].iloc[0]
        return section.to_dict()