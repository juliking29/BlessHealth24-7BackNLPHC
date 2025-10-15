import os
import logging
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
import tempfile

logger = logging.getLogger(__name__)

class ExcelGenerator:
    def __init__(self):
        self.temp_dir = tempfile.gettempdir()
    
    def generar_excel_historia_clinica(self, resultado_nlp: dict) -> str:
        """
        Genera un Excel bien formateado con los resultados del NLP.
        
        Args:
            resultado_nlp: Diccionario con los resultados del procesamiento NLP
            
        Returns:
            str: Ruta del archivo Excel generado
        """
        try:
            # Crear workbook
            wb = Workbook()
            
            # Remover hoja por defecto
            wb.remove(wb.active)
            
            # 🔹 HOJA 1: INFORMACIÓN BÁSICA
            self._crear_hoja_informacion_basica(wb, resultado_nlp)
            
            # 🔹 HOJA 2: DIAGNÓSTICOS Y PLAN DE MANEJO
            self._crear_hoja_diagnosticos_plan(wb, resultado_nlp)
            
            # 🔹 HOJA 3: HÁBITOS Y ESTILO DE VIDA
            self._crear_hoja_habitos_vida(wb, resultado_nlp)
            
            # 🔹 HOJA 4: ANTECEDENTES
            self._crear_hoja_antecedentes(wb, resultado_nlp)
            
            # 🔹 HOJA 5: OBSERVACIONES Y EPICRISIS
            self._crear_hoja_observaciones(wb, resultado_nlp)
            
            # Generar nombre de archivo
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            id_historia = resultado_nlp.get('id_historia', 'unknown')
            filename = f"historia_clinica_{id_historia}_{timestamp}.xlsx"
            file_path = os.path.join(self.temp_dir, filename)
            
            # Guardar archivo
            wb.save(file_path)
            logger.info(f"📊 Excel generado exitosamente: {file_path}")
            
            return file_path
            
        except Exception as e:
            logger.error(f"❌ Error generando Excel: {e}")
            raise
    
    def _crear_hoja_informacion_basica(self, wb, resultado_nlp):
        """Crea hoja de información básica del paciente"""
        ws = wb.create_sheet("INFORMACIÓN BÁSICA")
        
        # Estilos
        title_font = Font(bold=True, size=14, color="FFFFFF")
        header_font = Font(bold=True, size=12)
        cell_font = Font(size=11)
        title_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_fill = PatternFill(start_color="DCE6F1", end_color="DCE6F1", fill_type="solid")
        border = Border(left=Side(style='thin'), right=Side(style='thin'), 
                       top=Side(style='thin'), bottom=Side(style='thin'))
        
        # Título principal
        ws.merge_cells('A1:B1')
        ws['A1'] = "INFORMACIÓN BÁSICA DEL PACIENTE"
        ws['A1'].font = title_font
        ws['A1'].fill = title_fill
        ws['A1'].alignment = Alignment(horizontal='center')
        
        # Información básica
        datos_basicos = [
            ["ID Historia", resultado_nlp.get('id_historia', 'N/A')],
            ["ID Paciente", resultado_nlp.get('id_paciente', 'N/A')],
            ["Tipo de Sangre", resultado_nlp.get('tipo_sangre', 'No especificado')],
            ["Alergias", resultado_nlp.get('alergias', 'No especificado')],
            ["Enfermedades Crónicas", resultado_nlp.get('enfermedades_cronicas', 'No especificado')],
            ["Medicamentos Actuales", resultado_nlp.get('medicamentos_actuales', 'No especificado')],
            ["Fecha Creación", resultado_nlp.get('fecha_creacion', 'N/A')],
            ["Fecha Actualización", resultado_nlp.get('fecha_ultima_actualizacion', 'N/A')]
        ]
        
        # Escribir datos básicos
        for i, (campo, valor) in enumerate(datos_basicos, start=3):
            ws[f'A{i}'] = campo
            ws[f'B{i}'] = valor
            ws[f'A{i}'].font = header_font
            ws[f'A{i}'].fill = header_fill
            ws[f'B{i}'].font = cell_font
            
            # Aplicar bordes
            for cell in [ws[f'A{i}'], ws[f'B{i}']]:
                cell.border = border
        
        # Ajustar anchos de columna
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 40
    
    def _crear_hoja_diagnosticos_plan(self, wb, resultado_nlp):
        """Crea hoja de diagnósticos y plan de manejo"""
        ws = wb.create_sheet("DIAGNÓSTICOS Y PLAN")
        
        self._aplicar_estilos_titulo(ws, "A1", "DIAGNÓSTICOS Y PLAN DE MANEJO", 2)
        
        # Diagnósticos principales
        ws['A3'] = "DIAGNÓSTICOS PRINCIPALES"
        ws['A3'].font = Font(bold=True, size=12, color="366092")
        ws['A4'] = resultado_nlp.get('diagnosticos_principales', 'No especificado')
        ws['A4'].alignment = Alignment(wrap_text=True)
        
        # Diagnósticos diferenciales
        ws['A6'] = "DIAGNÓSTICOS DIFERENCIALES"
        ws['A6'].font = Font(bold=True, size=12, color="366092")
        ws['A7'] = resultado_nlp.get('diagnosticos_diferenciales', 'No especificado')
        ws['A7'].alignment = Alignment(wrap_text=True)
        
        # Plan de manejo
        ws['A9'] = "PLAN DE MANEJO"
        ws['A9'].font = Font(bold=True, size=12, color="366092")
        ws['A10'] = resultado_nlp.get('plan_manejo', 'No especificado')
        ws['A10'].alignment = Alignment(wrap_text=True)
        
        # Conducta y tratamiento
        ws['A12'] = "CONDUCTA Y TRATAMIENTO"
        ws['A12'].font = Font(bold=True, size=12, color="366092")
        ws['A13'] = resultado_nlp.get('conducta_tratamiento', 'No especificado')
        ws['A13'].alignment = Alignment(wrap_text=True)
        
        # Exámenes solicitados
        ws['A15'] = "EXÁMENES SOLICITADOS"
        ws['A15'].font = Font(bold=True, size=12, color="366092")
        ws['A16'] = resultado_nlp.get('examenes_solicitados', 'No especificado')
        ws['A16'].alignment = Alignment(wrap_text=True)
        
        # Remisiones
        ws['A18'] = "REMISIONES"
        ws['A18'].font = Font(bold=True, size=12, color="366092")
        ws['A19'] = resultado_nlp.get('remisiones', 'No especificado')
        ws['A19'].alignment = Alignment(wrap_text=True)
        
        ws.column_dimensions['A'].width = 60
        ws.column_dimensions['B'].width = 60
    
    def _crear_hoja_habitos_vida(self, wb, resultado_nlp):
        """Crea hoja de hábitos y estilo de vida"""
        ws = wb.create_sheet("HÁBITOS DE VIDA")
        
        self._aplicar_estilos_titulo(ws, "A1", "HÁBITOS Y ESTILO DE VIDA", 2)
        
        habitos = [
            ["Actividad Física", resultado_nlp.get('actividad_fisica', 'No especificado')],
            ["Alimentación Diaria", resultado_nlp.get('alimentacion_diaria', 'No especificado')],
            ["Sueño", resultado_nlp.get('suenio', 'No especificado')],
            ["Sexualidad", resultado_nlp.get('sexualidad', 'No especificado')],
            ["Viajes", resultado_nlp.get('viajes', 'No especificado')],
            ["Consumo de Alcohol", resultado_nlp.get('alcohol', 'No especificado')],
            ["Sustancias Psicoactivas", resultado_nlp.get('sustancias_psicoactivas', 'No especificado')]
        ]
        
        row = 3
        for habito, valor in habitos:
            ws[f'A{row}'] = habito
            ws[f'A{row}'].font = Font(bold=True)
            ws[f'A{row}'].fill = PatternFill(start_color="F0FFF0", end_color="F0FFF0", fill_type="solid")
            
            ws[f'B{row}'] = valor
            ws[f'B{row}'].alignment = Alignment(wrap_text=True)
            row += 1
        
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 50
    
    def _crear_hoja_antecedentes(self, wb, resultado_nlp):
        """Crea hoja de antecedentes"""
        ws = wb.create_sheet("ANTECEDENTES")
        
        self._aplicar_estilos_titulo(ws, "A1", "ANTECEDENTES MÉDICOS", 2)
        
        # Antecedentes personales
        ws['A3'] = "ANTECEDENTES PERSONALES"
        ws['A3'].font = Font(bold=True, size=12, color="366092")
        ws['A4'] = resultado_nlp.get('antecedentes_personales', 'No especificado')
        ws['A4'].alignment = Alignment(wrap_text=True)
        
        # Antecedentes familiares
        ws['A6'] = "ANTECEDENTES FAMILIARES"
        ws['A6'].font = Font(bold=True, size=12, color="366092")
        ws['A7'] = resultado_nlp.get('antecedentes_familiares', 'No especificado')
        ws['A7'].alignment = Alignment(wrap_text=True)
        
        ws.column_dimensions['A'].width = 60
        ws.column_dimensions['B'].width = 60
    
    def _crear_hoja_observaciones(self, wb, resultado_nlp):
        """Crea hoja de observaciones y epicrisis"""
        ws = wb.create_sheet("OBSERVACIONES")
        
        self._aplicar_estilos_titulo(ws, "A1", "OBSERVACIONES Y EPICRISIS", 2)
        
        # Educación al paciente
        ws['A3'] = "EDUCACIÓN AL PACIENTE"
        ws['A3'].font = Font(bold=True, size=12, color="366092")
        ws['A4'] = resultado_nlp.get('educacion_paciente', 'No especificado')
        ws['A4'].alignment = Alignment(wrap_text=True)
        
        # Epicrisis
        ws['A6'] = "EPICRISIS"
        ws['A6'].font = Font(bold=True, size=12, color="366092")
        ws['A7'] = resultado_nlp.get('epicrisis', 'No especificado')
        ws['A7'].alignment = Alignment(wrap_text=True)
        
        # Observaciones generales
        ws['A9'] = "OBSERVACIONES GENERALES"
        ws['A9'].font = Font(bold=True, size=12, color="366092")
        ws['A10'] = resultado_nlp.get('observaciones', 'No especificado')
        ws['A10'].alignment = Alignment(wrap_text=True)
        
        ws.column_dimensions['A'].width = 60
        ws.column_dimensions['B'].width = 60
    
    def _aplicar_estilos_titulo(self, ws, celda, titulo, merge_columns):
        """Aplica estilos al título de una hoja"""
        ws.merge_cells(f'{celda}:{chr(64 + merge_columns)}1')
        ws[celda] = titulo
        ws[celda].font = Font(bold=True, size=14, color="FFFFFF")
        ws[celda].fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        ws[celda].alignment = Alignment(horizontal='center')

# Instancia global
excel_generator = ExcelGenerator()

def generar_excel(resultado_nlp: dict) -> str:
    """
    Función principal para generar Excel desde los resultados NLP.
    
    Args:
        resultado_nlp: Resultados del procesamiento NLP (debe ser un diccionario)
        
    Returns:
        str: Ruta del archivo Excel generado
    """
    # Asegurarse de que estamos recibiendo un diccionario
    if not isinstance(resultado_nlp, dict):
        logger.error(f"❌ Error: Se esperaba un diccionario pero se recibió: {type(resultado_nlp)}")
        raise ValueError("El resultado NLP debe ser un diccionario")
    
    return excel_generator.generar_excel_historia_clinica(resultado_nlp)