import os
import json
from openpyxl import Workbook, load_workbook
import re

def get_tag_value(tags, prefix):    
    #Busca un tag que comience con el prefijo y extrae su valor.
    return next((re.sub(f"^{prefix}", "", tag) for tag in tags if tag.startswith(prefix)), None)
 
 