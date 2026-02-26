# 🎁 Sistema de Tarjetas de Regalo - Aplicación Web

Sistema completo de gestión de tarjetas de regalo con interface web moderna, autenticación de usuarios y control de permisos por roles.

## 📋 Características

✅ **Autenticación Segura** - Login con usuario y contraseña encriptado  
✅ **Control de Roles** - 3 perfiles diferentes (Administrador, Capitán, Cajera)  
✅ **Gestión de Tarjetas** - Crear, consultar, recargar y descontar saldos  
✅ **Permisos Granulares** - Diferentes operaciones según el rol  
✅ **Historial Completo** - Auditoría de todas las transacciones  
✅ **Interface Intuitiva** - Diseño moderno y responsivo  
✅ **Almacenamiento Persistente** - Los datos se guardan en JSON  

---

## 🚀 Instalación y Ejecución

### 1. Instalar Dependencias

```bash
pip install flask flask-cors
```

### 2. Ejecutar la Aplicación

```bash
python app.py
```

La aplicación se ejecutará en: **http://localhost:5000**

---

## 👥 Usuarios de Prueba

| Usuario | Código | Perfil |
|---------|--------|--------|
| admin | admin123 | Administrador |
| capitan | capitan123 | Capitán |
| cajera | cajera123 | Cajera |

---

## 🔐 Permisos por Rol

### Administrador
- ✅ Crear tarjetas
- ✅ Consultar saldo
- ✅ Recargar saldo
- ✅ **Descontar montos**
- ✅ Ver historial
- ✅ **Crear usuarios**
- ✅ **Listar usuarios**
- ✅ **Eliminar tarjetas**

### Capitán
- ✅ Crear tarjetas
- ✅ Consultar saldo
- ✅ Recargar saldo
- ✅ **Descontar montos**
- ✅ Ver historial
- ❌ Gestión de usuarios
- ❌ Eliminar tarjetas

### Cajera
- ✅ Crear tarjetas
- ✅ Consultar saldo
- ✅ Recargar saldo
- ❌ Descontar montos
- ✅ Ver historial
- ❌ Gestión de usuarios
- ❌ Eliminar tarjetas

---

## 📁 Estructura del Proyecto

```
Curso python/
├── app.py                          # Backend Flask
├── templates/
│   ├── login.html                 # Página de login
│   └── dashboard.html             # Panel principal
├── static/
│   ├── css/
│   │   └── style.css             # Estilos CSS
│   └── js/
│       └── script.js             # Lógica del cliente
├── tarjetas.json                  # Base de datos de tarjetas
└── usuarios.json                  # Base de datos de usuarios
```

---

## 🔄 Flujo de Uso

### 1. **Login**
- Ingresa tus credenciales (usuario y código)
- El sistema valida y crea una sesión

### 2. **Panel Principal**
- Ves todas las tarjetas registradas
- El menú se adapta según tu perfil

### 3. **Operaciones Disponibles**
- **Crear Tarjeta**: Genera una nueva tarjeta con folio único
- **Consultar**: Verifica saldo y datos de una tarjeta
- **Recargar**: Añade dinero a una tarjeta
- **Descontar** (Capitán/Admin): Realiza compras/transacciones
- **Historial**: Ve todas las transacciones de una tarjeta

### 4. **Administración** (Solo Admin)
- Crear nuevos usuarios
- Asignar roles
- Listar usuarios existentes

---

## 📊 Datos Almacenados

### tarjetas.json
```json
{
  "ABC123DE": {
    "folio": "ABC123DE",
    "titular": "Juan Pérez",
    "saldo": 450.50,
    "saldo_original": 500.00,
    "fecha_creacion": "2026-02-17 10:30:45",
    "historial": [...]
  }
}
```

### usuarios.json
```json
{
  "admin": {
    "nombre": "Administrador",
    "codigo": "hash_encriptado",
    "perfil": "administrador",
    "fecha_creacion": "2026-02-17 10:30:45"
  }
}
```

---

## 🔗 API Endpoints

### Autenticación
- `POST /api/login` - Iniciar sesión
- `POST /api/logout` - Cerrar sesión
- `GET /api/perfil` - Obtener perfil del usuario

### Tarjetas
- `POST /api/tarjetas/crear` - Crear nueva tarjeta
- `GET /api/tarjetas/consultar/<folio>` - Consultar saldo
- `GET /api/tarjetas/listar` - Listar todas
- `POST /api/tarjetas/recargar` - Recargar saldo
- `POST /api/tarjetas/descontar` - Descontar monto
- `GET /api/tarjetas/historial/<folio>` - Ver historial
- `DELETE /api/tarjetas/eliminar/<folio>` - Eliminar (Admin)

### Usuarios (Admin)
- `GET /api/usuarios/listar` - Listar usuarios
- `POST /api/usuarios/crear` - Crear usuario

---

## ⚙️ Configuración

### Cambiar Puerto
Edita la última línea de `app.py`:
```python
app.run(debug=True, port=8000)  # Cambiar 5000 por tu puerto
```

### Cambiar Clave Secreta
En `app.py`, modifica:
```python
app.secret_key = "tu_clave_super_segura_aqui"
```

---

## 🛡️ Seguridad

- ✅ Las contraseñas se encriptan con SHA256
- ✅ Las sesiones están protegidas
- ✅ Control de permisos en servidor
- ✅ CORS habilitado para solicitudes seguras
- ✅ Validación de entrada en cliente y servidor

---

## 🐛 Solución de Problemas

### Error: "ModuleNotFoundError: No module named 'flask'"
```bash
pip install flask flask-cors
```

### Error: "Address already in use"
El puerto 5000 ya está en uso. Cambia el puerto en `app.py`

### Las tarjetas no se guardan
Verifica que tengas permisos de escritura en la carpeta

---

## 📝 Notas

- El sistema usa archivos JSON para almacenamiento (para producción, usa una base de datos)
- Los datos se guardan automáticamente después de cada operación
- Cada transacción queda registrada con fecha, hora y usuario

---

## 📞 Soporte

Si encuentras problemas, revisa:
1. Los archivos JSON existen en la carpeta
2. Flask está instalado correctamente
3. El puerto 5000 está disponible
4. La terminal muestra errores específicos

---

## ☁️ Despliegue en Render

1. Crea un repositorio GitHub con este proyecto y empuja los cambios:
   ```bash
   git init
   git add .
   git commit -m "Preparar app para despliegue"
   git branch -M main
   git remote add origin https://github.com/<tu_usuario>/<tu_repo>.git
   git push -u origin main
   ```

2. En Render.com crea un **New Web Service** y conecta con tu repositorio.
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app --bind 0.0.0.0:$PORT`
   - Runtime: Python 3

3. Variables de entorno en Render:
   - `SECRET_KEY` (una cadena segura)
   - `DATABASE_URL` (la URL de Postgres proporcionada por Render; opcional si usas SQLite)

4. Con Postgres la aplicación compartirá datos entre sucursales; SQLite funciona por defecto en local.

5. Cada push a `main` dispara un despliegue automático.

6. La URL pública generada podrá ser usada por cualquier sucursal.

¡Disfruta del sistema! 🎁
