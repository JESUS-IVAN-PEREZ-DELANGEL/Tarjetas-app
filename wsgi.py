# Configuración para PythonAnywhere
# NO EDITES ESTO, ES AUTOMÁTICO

import os
import sys

# Agregar la carpeta del proyecto al path
project_folder = os.path.expanduser('~/mysite')
if project_folder not in sys.path:
    sys.path.insert(0, project_folder)

# Importar la aplicación
from app import app as application

# Para desarrollo local
if __name__ == '__main__':
    application.run(debug=False, host='0.0.0.0', port=5000)
