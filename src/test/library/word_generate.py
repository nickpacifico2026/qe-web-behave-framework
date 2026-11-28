import re
import os
import shutil
from docx import Document
from docx.shared import Inches
from docx.shared import Pt
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import datetime
from PIL import ImageGrab
from PIL import Image
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service as ServiceChrome
from selenium import webdriver
import configparser
import platform
import psutil
from docxtpl import DocxTemplate
import random

# Constantes
#PATH_RELATIVE_WORD = os.path.join(os.getcwd(), "src", "test", "resources","template","Plantilla2.docx")
PATH_RELATIVE_WORD = os.path.join(os.getcwd(), "src", "test", "resources","Plantilla.docx")
TEMPLATE = 'template.png'
WORD_NAME_STANDAR = 'nombre_estandar_archivo_word.docx'
WORD_EXTENSION = '.docx'

def generate_word_from_table(nombre,apellido,correo,telefono):
    config = configparser.ConfigParser()
    config.read('browser.properties')
    browser = config.get('General', 'browser')
    # Obtener el nombre del host
    hostname = platform.node()
    # Obtener el nombre de usuario
    username = psutil.users()[0].name
    # Obtener el sistema operativo y su versión
    os_info = platform.platform()
    # Obtener la información de la CPU
    cpu_info = platform.processor()
    # Obtener el número de núcleos de la CPU
    cpu_cores = psutil.cpu_count(logical=False)
    # Obtener la cantidad total de memoria RAM
    total_memory = psutil.virtual_memory().total
    # Obtener la zona horaria
    timezone_info = generar_hora()
    # Obtener la fecha y hora actual
    current_datetimex = generar_fecha()

    # Cargar la plantilla de Word
    doc = DocxTemplate(temp_word_file)
    # Renderizar la plantilla con los datos generados
    context = {
        'hostname': hostname,
        'username': username,
        'os_info': os_info,
        'cpu_info': cpu_info,
        'cpu_cores': cpu_cores,
        'total_memory': total_memory,
        'timezone_info': timezone_info,
        'current_datetimex': current_datetimex,
        'browser': browser,
        'nombre' : nombre,
        'apellido': apellido,
        'correo': correo,
        'telefono': telefono
    }
    doc.render(context)
    doc.save(os.path.join(temp_word_file))


# def start_up_word(name):
#     insert_template = None
#     try:
        
#         # Crear una carpeta temporal para guardar el archivo de Word
#         carpeta = 'Evidencias'
#         os.makedirs(carpeta, exist_ok=True)

#         global temp_word_file 
#         temp_word_file = os.path.join(carpeta, f'{name}-{generar_secuencia()}{WORD_EXTENSION}')
#         # Copiar la plantilla existente (si la hay) al directorio temporal
#         file_unique = PATH_RELATIVE_WORD
#         copy_existent_word(file_unique)
#         # Crear un nuevo documento de Word
#         global document
#         document = Document(os.path.join(os.getcwd(), temp_word_file))
        
#         # Agregar un párrafo al documento
#         #paragraph = document.add_paragraph()
#         #run
#         #run = paragraph.add_run()
#         # Guardar el documento de Word en un archivo
        
#         document.save(os.path.join(os.getcwd(), temp_word_file))
        
        

#     except Exception as e:
#         print(f"[ERROR] {e}")
#     finally:
#         if insert_template:
#             insert_template.close()

#     print("[LOG] Word generado")


def start_up_word(name):
    global temp_word_file
    global document

    carpeta = 'Evidencias'
    os.makedirs(carpeta, exist_ok=True)

    # Limpiar caracteres no permitidos por Windows
    nombre_seguro = re.sub(r'[<>:"/\\|?*]', '_', name)
    nombre_seguro = nombre_seguro.strip().rstrip('.')

    temp_word_file = os.path.join(
        carpeta,
        f'{nombre_seguro}-{generar_secuencia()}{WORD_EXTENSION}'
    )

    # Validar que exista la plantilla
    if not os.path.isfile(PATH_RELATIVE_WORD):
        raise FileNotFoundError(
            f'No se encontró la plantilla: {PATH_RELATIVE_WORD}'
        )

    # Copiar la plantilla al archivo de evidencia
    shutil.copyfile(PATH_RELATIVE_WORD, temp_word_file)

    # Inicializar el documento
    document = Document(temp_word_file)
    document.save(temp_word_file)

    print(f'[LOG] Word generado correctamente: {temp_word_file}')


def crear_tabla_inicio(casoPrueba,precondiciones,resultadoEsperado,context):
    # Añadir un párrafo al final del documento
    #doc.add_paragraph()
    ROW1=4
    COL1=4
    # Establecer la fuente y el tamaño del texto
    style = document.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(10)

    # Añadir una tabla con 3 filas y 4 columnas
    table = document.add_table(rows=ROW1, cols=COL1)
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER

    table.style = 'Table Grid'
    #'Table Grid'
    # Ajustar el ancho de las columnas
    for column in table.columns:
        for cell in column.cells:
            cell.width = document.sections[0].page_width / 4.6

    # Añadir bordes y alinear verticalmente las celdas
    for i in range(ROW1):
        for o in range(COL1):
            table.cell(i, o).vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


    # Rellenar la tabla con los datos
    set_cell_text(table.cell(0,0),"QA Agile: ",bold=True,background_color=colorRGB("GRIS"))
    set_cell_text(table.cell(0,1),"Equipo de automatización")

    set_cell_text(table.cell(0,2),"Fecha Ejecución: ",bold=True,background_color=colorRGB("GRIS"))
    set_cell_text(table.cell(0,3),generar_fecha())

    set_cell_text(table.cell(1,0),"Caso de Prueba: ",bold=True,background_color=colorRGB("GRIS"))
    set_cell_text(table.cell(1,1),casoPrueba)
    
    set_cell_text(table.cell(1,2),"Estado: ",bold=True,background_color=colorRGB("GRIS"))
    set_cell_text(table.cell(1,3),"")

    set_cell_text(table.cell(2,0),"Precondiciones:\n(Data,Accesos, ...) ",bold=True,background_color=colorRGB("GRIS"))
    set_cell_text(table.cell(2,1),precondiciones)

    config = configparser.ConfigParser()
    config.read('browser.properties')
    browser = config.get('General', 'browser')
    set_cell_text(table.cell(2,2),"Entorno de prueba: ",bold=True,background_color=colorRGB("GRIS"))
    set_cell_text(table.cell(2,3),browser)
    
    set_cell_text(table.cell(3,0),"Resultado Esperado: ",bold=True,background_color=colorRGB("GRIS"))
    table.cell(3, 1).merge(table.cell(3, 3))
    set_cell_text(table.cell(3,1),resultadoEsperado)


    # Añadir un párrafo al final del documento
    document.add_paragraph()
    document.save(os.path.join(os.getcwd(), temp_word_file))
    print("[LOG] Se crea tabla Inicio")

def consultaHBIdentity(doc_cliente,connection):
    try:
        cursor = connection.cursor()
        query = f"""
                select y.id,y.documentnumber,y.documenttype,y.clientid,y.status,y.type,
                y.typelock,y.appversion,y.channel
                from  edyficar.hb_identity y
                where y.documentnumber = '{doc_cliente}'
                """
        cursor.execute(query)
 
        columns = [col[0] for col in cursor.description]  # Obtener los nombres de las columnas
        rows = []
        for row in cursor:
            row_dict = {col: val for col, val in zip(columns, row)}
            rows.append(row_dict)
        return rows, columns
    except cx_Oracle.DatabaseError as e:
        error, = e.args
        print(f"Error al conectar: {error.message}")
    finally:
        cursor.close()
 
def crearTablaBD(resultado,columnas,nombreTabla):
    # Añadir un párrafo al final del documento
    #doc.add_paragraph()
    ROW1=len(resultado)+1
    COL1=len(columnas)
 
    p = document.add_paragraph()
    run = p.add_run(f"{nombreTabla}")
    run.font.name = 'Calibri'
    run.font.size = Pt(12)
    run.bold= True
    # Establecer la fuente y el tamaño del texto
    style = document.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(8)
 
    # Añadir una tabla con 3 filas y 4 columnas
    table = document.add_table(rows=ROW1, cols=COL1)
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
 
    table.style = 'Table Grid'
    #'Table Grid'
    # Ajustar el ancho de las columnas
    for column in table.columns:
        for cell in column.cells:
            cell.width = document.sections[0].page_width / 4.6
 
    # Añadir bordes y alinear verticalmente las celdas
    for i in range(ROW1):
        for o in range(COL1):
            table.cell(i, o).vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
 
    for i, col in enumerate(columnas):
        # print(f'(0,{i})')
        # print(col)
        set_cell_text(table.cell(0,i),f"{str(col)}: ",bold=False,background_color=colorRGB("GRIS"))
 
    for i, row in enumerate(resultado):
        for j, (col, val) in enumerate(row.items()):
            # print(f'({i+1},{j})')
            # print(val)
            set_cell_text(table.cell(i+1,j),str(val))
 
    # Añadir un párrafo al final del documento
    document.add_paragraph()
    document.save(os.path.join(os.getcwd(), temp_word_file))
    print("[LOG] Se crea tabla según BD")

def copy_existent_word(file):
    try:
        # Copiar el archivo existente a la ubicación deseada
        copy_file = os.path.join(os.getcwd(), temp_word_file)
        shutil.copyfile(file, copy_file)
    except Exception as e:
        print(f"[ERROR] {e}")


def add_image_to_word(driver):
    try:
        document = Document(os.path.join(os.getcwd(), temp_word_file))
        # Agregar un párrafo al documento
        paragraph = document.add_paragraph()
        # Crear un nuevo objeto run para el párrafo
        run = paragraph.add_run()
        # Tomar una captura de pantalla
        if not os.path.exists('screenshots'):
            os.makedirs('screenshots')
        nombreImg= f"{generar_secuencia()}-{random.randint(10, 100)}.png"
        filepath = os.path.join('screenshots', nombreImg)
        screenshot = driver.get_screenshot_as_png()
        with open(filepath, "wb") as file:
            file.write(screenshot)

        # Insertar la imagen en el documento Word
        run.add_picture(filepath, width=Inches(7),height=Inches(3))
        paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        run.add_break()
        document.save(os.path.join(os.getcwd(), temp_word_file))
        return nombreImg
    except Exception as e:
        print(f"[ERROR] {e}")
    finally:
        print("[LOG] Imagen agregada a Word")

def send_text(texto):
    document = Document(os.path.join(os.getcwd(), temp_word_file))
    # Agregar un párrafo al documento
    paragraph = document.add_paragraph()

    # Crear un nuevo objeto run para el párrafo
    run = paragraph.add_run()

    run.text = f"Fecha : {generar_fecha()}, Hora : {generar_hora()} | {texto}"
    run.add_tab()
    run.font.name = "Century Gothic"
    run.font.size = Pt(9)
    document.save(os.path.join(os.getcwd(), temp_word_file))

def borrar_word():
    try:
        os.remove(os.path.join(os.getcwd(), temp_word_file))
        print("[LOG] Word Eliminado")
    except Exception as e:
        print(f"[ERROR] {e}")

def agregar_tabla(titulo, columnas, filas):
    """Tabla en el Word del caso (abre el archivo actual para no perder las capturas ya agregadas)."""
    doc = Document(os.path.join(os.getcwd(), temp_word_file))
    p = doc.add_paragraph()
    run = p.add_run(titulo)
    run.font.name = 'Calibri'
    run.font.size = Pt(11)
    run.bold = True
    table = doc.add_table(rows=len(filas) + 1, cols=len(columnas))
    table.style = 'Table Grid'
    for j, col in enumerate(columnas):
        set_cell_text(table.cell(0, j), str(col), bold=True, background_color=colorRGB("GRIS"), tamañoLetra=Pt(8))
    for i, fila in enumerate(filas, start=1):
        for j, valor in enumerate(fila):
            color = None
            if str(valor) == "NO CUMPLE":
                color = colorStatus("FAILED")
            elif str(valor) == "OK":
                color = colorStatus("PASSED")
            set_cell_text(table.cell(i, j), str(valor), background_color=color, tamañoLetra=Pt(8))
    doc.add_paragraph()
    doc.save(os.path.join(os.getcwd(), temp_word_file))


def end_to_word(status,context):
    try:
        #Actualizar el Estado de la prueba en el Word
        document = Document(os.path.join(os.getcwd(), temp_word_file))
        table = document.tables[0]
        set_cell_text(table.cell(1,3),status.upper(),background_color=colorStatus(status.upper()))
        document.save(os.path.join(temp_word_file))

        # Nombre final: <clave de Xray>-<ESTADO>.docx (o el nombre temporal si el caso no tiene clave).
        # Nunca sobrescribe la evidencia de otro caso: agrega _2, _3...
        base_nombre = getattr(context, 'CasoPrueba', '') or os.path.basename(temp_word_file)[:-len(WORD_EXTENSION)]
        context.evidencia_base = base_nombre
        base = os.path.join("Evidencias", f"{base_nombre}-{status.upper()}")
        file_with_new_name, n = f"{base}{WORD_EXTENSION}", 2
        while os.path.exists(file_with_new_name):
            file_with_new_name, n = f"{base}_{n}{WORD_EXTENSION}", n + 1
        print(f"[LOG] Nuevo nombre del word {file_with_new_name}")
        os.replace(temp_word_file, file_with_new_name)

        print("[LOG] Word cerrado")

    except Exception as e:
        print(f"[ERROR] {e}")
    
def generar_secuencia():
    # Obtener la fecha y hora actual en el formato "dd-MM-yyyy_hh-mm-ss"
    now = datetime.datetime.now()
    formatted_date = now.strftime("%d-%m-%Y_%H-%M-%S")
    return formatted_date

def set_cell_text(cell, text, bold=False, underline=False, background_color=None,alignment =WD_ALIGN_PARAGRAPH.CENTER,tipoLetra='Calibri',tamañoLetra=Pt(10)):
        run = cell.paragraphs[0].add_run(text)
        run.bold = bold
        run.underline = underline
        run.font.name = tipoLetra
        run.font.size = tamañoLetra
        cell.paragraphs[0].paragraph_format.alignment = alignment
        if background_color:
            cell_fill = OxmlElement('w:shd')
            cell_fill.set(qn('w:fill'),background_color)
            cell._element.get_or_add_tcPr().append(cell_fill)
        

def colorRGB(color):
    if color == "GRIS":
        return 'D3D3D3'
    else:
        return 'FAFAFA'
    
def colorStatus(status):
    if status == "PASSED":
        return '68FF00'
    else:
        return 'FF0000' 


def generar_fecha():
    # Obtener la fecha actual en el formato "dd/MM/yyyy"
    now = datetime.datetime.now()
    formatted_date = now.strftime("%d/%m/%Y")
    return formatted_date

def generar_hora():
    # Obtener la hora actual en el formato "hh:mm:ss"
    now = datetime.datetime.now()
    formatted_time = now.strftime("%H:%M:%S")
    return formatted_time