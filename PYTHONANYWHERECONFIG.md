# 🚀 GUÍA PASO A PASO PARA PYTHON ANYWHERE

## 1️⃣ DESCARGAR LOS ARCHIVOS

Los archivos están en tu carpeta local:
```
c:\Users\ivan-\OneDrive\Escritorio\Curso python-copilot\python_ejercicios-main\Python-cursos\Curso python
```

Necesitas estos archivos:
- ✅ app.py
- ✅ wsgi.py
- ✅ requirements.txt
- ✅ Carpeta: templates/ (con login.html y dashboard.html)
- ✅ Carpeta: static/ (con css/ y js/)

---

## 2️⃣ LOG IN EN PYTHONANYWHERE

1. Ve a: https://www.pythonanywhere.com
2. Haz login con tu cuenta
3. Ve al Dashboard

---

## 3️⃣ CREA LA CARPETA DEL PROYECTO

1. En el Dashboard, click en **"Consoles"** en la parte superior
2. Abre una **"Bash console"**
3. Ejecuta estos comandos:

```bash
cd ~
mkdir mysite
cd mysite
```

---

## 4️⃣ SUBE LOS ARCHIVOS

**Opción A: Desde Files (Más Fácil)**

1. En el Dashboard, ve a **"Files"**
2. Navega a: `/home/tunombre/mysite/`
3. Sube estos archivos:
   - `app.py`
   - `wsgi.py`
   - `requirements.txt`
4. Crea nuevas carpetas:
   - `templates` y sube `login.html` y `dashboard.html`
   - `static/css` y sube `style.css`
   - `static/js` y sube `script.js`

**Opción B: Desde Bash (Terminal)**

```bash
cd ~/mysite
# Aquí pegas el contenido de app.py, wsgi.py, etc.
```

---

## 5️⃣ INSTALA DEPENDENCIAS

En la **Bash console**, ejecuta:

```bash
pip install flask flask-cors
```

---

## 6️⃣ CONFIGURA LA APLICACIÓN WEB

1. En Dashboard, ve a **"Web"** (en la parte superior)
2. Click en **"Add a new web app"**
3. Selecciona:
   - **Python 3.10**
   - **Manual configuration**
4. Completa el formulario

5. Una vez creada, edita el archivo de configuración WSGI:
   - En Web, verás un link: **"Go to directory /var/www/"`
   - Abre el archivo: `/var/www/tunombre_pythonanywhere_com_wsgi.py`
   - **REEMPLAZA TODO** con el contenido de tu `wsgi.py`

6. En **"Virtualenv"**, selecciona tu Python 3.10

---

## 7️⃣ RECARGA LA APLICACIÓN

En el panel **"Web"**, presiona el botón **"Reload tunombre.pythonanywhere.com"** (verde)

---

## 8️⃣ VE A TU APLICACIÓN

Tu URL será:
```
https://tunombre.pythonanywhere.com
```

Reemplaza "tunombre" con el nombre de tu usuario en PythonAnywhere.

---

## ✅ CREDENCIALES PARA PROBAR

- **Usuario:** admin | **Código:** admin123
- **Usuario:** capitan | **Código:** capitan123
- **Usuario:** cajera | **Código:** cajera123

---

## 🐛 SI ALGO FALLA

1. En **"Web"**, scroll hacia abajo
2. Mira los **"Error logs"** (donde dice "Log files")
3. Dime qué error aparece

---

## ⚠️ IMPORTANTE

PythonAnywhere resetea archivos cada vez. Para datos persistentes:

**Opción 1: Usar Database (Recomendado)**
- Migrar a SQLite o PostgreSQL

**Opción 2: Usar Dropbox/Google Drive**
- Guardar JSON en la nube

Por ahora, tus JSON se guardarán en la carpeta `/home/tunombre/mysite/`

---

¿Necesitas ayuda con algún paso específico?
