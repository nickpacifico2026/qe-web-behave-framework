import os

html_features_template = os.path.join(os.getcwd(), "src", "test", "resources", "template_html", "overview-features.html")
html_for_each_feature_template = os.path.join(os.getcwd(), "src", "test", "resources", "template_html", "report-feature.html")
report_folder_path = os.path.join(os.getcwd(), "src", "test", "reports")
template_folder_path = os.path.join(os.getcwd(), "src", "test", "resources", "template_html")
source_files = ["logo.png", "main.js", "style.css", "icon.ico"]
source_dir_path = os.getcwd()
source_directories = ["screenshots"]
json_behave_path = os.path.join(os.getcwd(), "json.pretty.output")
json_new_path = os.path.join(os.getcwd(), "New.pretty.output")
word_path1 = os.path.join(os.getcwd(), "Evidencias")



# Azure Table Storage (registro opcional de cada escenario). Nombres por variable de entorno:
# en el pipeline como variables, en local con $env:... Nada de nombres reales en el código.
account_name = os.environ.get('AZURE_STORAGE_ACCOUNT_NAME', '')        # cuenta de Storage
table_name = os.environ.get('AZURE_TABLE_NAME', 'ResultadosAutomatizacion')
key_vault_name = os.environ.get('AZURE_KEY_VAULT_NAME', '')            # Key Vault con la clave del Storage
secret_storage_account_key = os.environ.get('AZURE_KEY_VAULT_SECRET', 'storage-account-key')

# La clave NUNCA va en el código. Se lee de la variable de entorno (pipeline: variable secreta)
# o, si no existe, del Key Vault (ver storage_connection.get_table_client).
account_key = os.environ.get('AZURE_STORAGE_ACCOUNT_KEY', '')
