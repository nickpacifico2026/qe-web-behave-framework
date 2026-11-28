import os
import sys
import configparser
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service as ServiceChrome
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.edge.service import Service as ServiceEdge
from selenium import webdriver
from selenium.webdriver import EdgeOptions
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from behave import fixture, use_fixture
from datetime import datetime
import src.test.library.word_generate as generateWord
from src.test.library.utils import *
from src.test.library.variables import *
from src.test.library.storage_connection import *
from src.test.library.db_connection import *
from src.test.library import config_ambiente, resultados

def before_all(context):
    context.newNames = []
    context.hostname=os.environ.get('COMPUTERNAME','')
    context.step_img = []
    
    # Configuración de la conexión a la base de datos
    config = configparser.ConfigParser()
    config.read('browser.properties')
    context.log = config.get('General', 'log')
    context.proyecto= config.get('General','proyecto')
    context.log = os.environ.get('LOG_TABLA') or context.log
    context.proyecto = os.environ.get('PROYECTO') or context.proyecto
    log = context.log
    if log.lower()=='true':
        context.table_client = get_table_client()
    resultados.iniciar(context)

    # Ambiente (config/ambientes.json): bloqueo de ambientes protegidos y "despertar" del servicio
    context.error_ambiente = False
    if not context.config.dry_run:
        try:
            context.variables_ambiente = config_ambiente.cargar_ambiente()
            config_ambiente.validar_permitido(context.variables_ambiente)
            print(f"[LOG] Ambiente: {context.variables_ambiente['ambiente']} -> {context.variables_ambiente['baseUrl']}")
            config_ambiente.despertar(context.variables_ambiente)
        except config_ambiente.ErrorAmbiente as e:
            context.error_ambiente = True   # after_all no arma reportes vacíos
            print(f"[ERROR] {e}")
            raise
    else:
        context.variables_ambiente = {}

def after_all(context):
    resultados.guardar(context, getattr(context, 'variables_ambiente', {}).get('ambiente', ''))
    if getattr(context, 'error_ambiente', False):
        print("[LOG] No se generan reportes: la ejecución se detuvo antes de empezar (ver [ERROR] arriba)")
        return
    if not hasattr(context, 'evidence_path'):
        modify_json_behave(context.step_img, json_behave_path, json_new_path,context.newNames)
        
        # Generate the HTML report
        data_json_path= os.path.join(os.getcwd(), "New.pretty.output")
        data = process_data_json(data_json_path)
        total_scenarios, total_steps, scenarios_information= count_total_scenarios_and_steps(data)
        report_folder = create_report_folder(template_folder_path, report_folder_path, source_files, source_directories, source_dir_path, word_path1)
        
        delete_screenshots_folder(source_directories)
        
        generate_html_for_all_features(html_features_template, report_folder, data, total_scenarios, total_steps, scenarios_information)
        generate_html_for_each_feature(html_for_each_feature_template, report_folder, data)
        json_to_junit('json.pretty.output', 'output.xml')
        
        # Borrar la carpeta de evidencias
        if os.path.exists(word_path1):
            shutil.rmtree(word_path1)
            print(f"La carpeta '{word_path1}' ha sido borrada.")
        else:
            print(f"La carpeta '{word_path1}' no existe.")


def _servicio(service_cls, manager_cls, config):
    """Driver en este orden:
    1) ruta fija: variable WEBDRIVER_PATH o 'driver_path' en browser.properties (red sin internet),
    2) webdriver-manager (descarga, necesita internet),
    3) Selenium Manager (incluido en Selenium 4.6+; resuelve el driver solo).
    """
    ruta = os.environ.get('WEBDRIVER_PATH') or config.get('General', 'driver_path', fallback='').strip()
    if ruta:
        return service_cls(ruta)
    try:
        return service_cls(manager_cls().install())
    except Exception as e:
        print(f"[WARN] webdriver-manager no pudo descargar el driver ({e.__class__.__name__}); se usa Selenium Manager")
        return service_cls()


@fixture
def navegador(context):
    config = configparser.ConfigParser()
    config.read('browser.properties')
    # BROWSER y HEADLESS por variable de entorno (pipeline) tienen prioridad sobre browser.properties
    browser = (os.environ.get('BROWSER') or config.get('General', 'browser')).lower()
    headless = (os.environ.get('HEADLESS') or config.get('General', 'headless')).lower() == 'true'
    en_linux = sys.platform.startswith('linux')
    # Ambientes QA con certificado interno: ignore_cert=true en browser.properties
    ignorar_cert = config.get('General', 'ignore_cert', fallback='true').lower() == 'true'

    if browser == "chrome":
        options = Options()
        if os.environ.get('CHROME_BINARY'):          # Chrome/Chromium en una ruta no estándar
            options.binary_location = os.environ['CHROME_BINARY']
        if ignorar_cert:
            options.add_argument("--ignore-certificate-errors")
        if headless:
            options.add_argument("--headless=new")
            options.add_argument("--window-size=1366,900")
        if en_linux:                                  # contenedores y agentes Linux (GitHub Actions)
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
        context.driver = webdriver.Chrome(service=_servicio(ServiceChrome, ChromeDriverManager, config), options=options)

    elif browser == "firefox":
        options = FirefoxOptions()
        if ignorar_cert:
            options.add_argument("--ignore-certificate-errors")
        if headless:
            options.add_argument("--headless")
        context.driver = webdriver.Firefox(service=_servicio(Service, GeckoDriverManager, config), options=options)

    elif browser == "edge":
        options = EdgeOptions()
        if ignorar_cert:
            options.add_argument("--ignore-certificate-errors")
        if headless:
            options.add_argument("--headless=new")
        context.driver = webdriver.Edge(service=_servicio(ServiceEdge, EdgeChromiumDriverManager, config), options=options)

    else:
        raise ValueError(f"Navegador no soportado: {browser} (use chrome, firefox o edge)")
    yield context.driver


def before_scenario(context, scenario):
    print("Inicializando el navegador...")
    use_fixture(navegador, context)
    context.start_time=datetime.now()
    generateWord.start_up_word(scenario.name)
    context.name_scenario = scenario.name

    #Inicializacion conexion a BD
    config = configparser.ConfigParser()
    config.read('database.properties')
    context.flagBD = config.get('Database', 'Ejecutar')
    
    if context.flagBD.lower() =='true':
        context.conexionBD = connectionBD()

    

def after_scenario(context, scenario):
    # Si el navegador no llegó a abrir, no se enmascara el error original con un AttributeError
    if getattr(context, 'driver', None):
        context.driver.quit()
    #Cerrar conexion a BD
    if context.flagBD.lower() =='true' and getattr(context, 'conexionBD', None):
        context.conexionBD.close()
        print("[LOG] Se cierra la conexion a la BD")

    if getattr(context, 'state', None) is not None:
        generateWord.borrar_word()
        resultados.registrar(context, scenario, getattr(context, 'nameEscenario', scenario.name), "",
                             excel=getattr(context, 'excel', ''), hoja=getattr(context, 'hoja', ''),
                             datos=getattr(context, 'datos', ''))
        scenario.set_status("skipped")

        scenario_NewName = {
            'scenario_name': scenario.name,
            'scenario_new_name': "Escenario Skipeado"
        }
        context.newNames.append(scenario_NewName)

    else:
        if hasattr(context, 'nameEscenario'):
            scenario_NewName = {
                'scenario_name': scenario.name,
                'scenario_new_name': context.nameEscenario
            }
            context.newNames.append(scenario_NewName)

        generateWord.end_to_word(scenario.status.name,context)
        # Un registro por caso (Xray y paquete de evidencias para SharePoint: tools/xray)
        resultados.registrar(context, scenario, getattr(context, 'nameEscenario', scenario.name),
                             getattr(context, 'evidencia_base', ''), clave=getattr(context, 'CasoPrueba', ''),
                             excel=getattr(context, 'excel', ''),
                             hoja=getattr(context, 'hoja', ''), datos=getattr(context, 'datos', ''))
        
        # Guardar los resultados del escenario en la base de datos
        log = context.log
        if log.lower()=='true':
            try:
                context.end_time = datetime.now()
                context.timer = context.end_time - context.start_time
                context.estado = str(scenario.status).split('.')[-1].capitalize()
                context.framework = "Web"
                save_to_table(context, scenario)
            except Exception as e:
                print(f"Error al guardar datos del escenario en la base de datos: {e}")

def before_step(context, step):
    context.nameImg=[]

def after_step(context, step):
    if getattr(context, 'state', None) is None:
        if hasattr(context,"nameImg"):
            step_img={
                'scenario_name': context.name_scenario,
                'step_name': step.name,
                'imagen': context.nameImg
            }
            context.step_img.append(step_img)
    else:
        step_img={
                'scenario_name': context.name_scenario,
                'step_name': step.name,
                'imagen': context.nameImg
            }
        context.step_img.append(step_img)