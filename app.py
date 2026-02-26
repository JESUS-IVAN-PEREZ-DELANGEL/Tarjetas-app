import json
import uuid
from datetime import datetime
import os
import hashlib
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
from functools import wraps
from flask_sqlalchemy import SQLAlchemy

# Archivos para almacenar datos
# database configuration (sqlite fallback or use DATABASE_URL env variable)
DB_FILE = "data.db"
database_url = os.environ.get('DATABASE_URL')

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = database_url or f'sqlite:///{DB_FILE}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# secret key can also be provided from environment
app.secret_key = os.environ.get('SECRET_KEY', "tu_clave_secreta_super_segura_2025")

db = SQLAlchemy(app)
CORS(app)


# removed earlier initialization; configured above with database settings

# --- models and systems using SQLAlchemy ---

class User(db.Model):
    id = db.Column(db.String, primary_key=True)
    nombre = db.Column(db.String)
    codigo = db.Column(db.String)
    perfil = db.Column(db.String)
    fecha_creacion = db.Column(db.String)

class Tarjeta(db.Model):
    folio = db.Column(db.String, primary_key=True)
    titular = db.Column(db.String)
    saldo = db.Column(db.Float)
    saldo_original = db.Column(db.Float)
    fecha_creacion = db.Column(db.String)

class Historial(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    folio = db.Column(db.String, db.ForeignKey('tarjeta.folio'))
    tipo = db.Column(db.String)
    monto = db.Column(db.Float)
    saldo_tras_operacion = db.Column(db.Float)
    fecha = db.Column(db.String)
    descripcion = db.Column(db.String)
    usuario = db.Column(db.String)

class SistemaUsuarios:
    def __init__(self):
        self._create_defaults()

    def _create_defaults(self):
        defaults = [
            ("admin", "Administrador", "admin123", "administrador"),
            ("capitan", "Capitán", "capitan123", "capitan"),
            ("cajera", "Cajera", "cajera123", "cajera"),
        ]
        for uid, nombre, clave, perfil in defaults:
            if not User.query.get(uid):
                user = User(
                    id=uid,
                    nombre=nombre,
                    codigo=self.encriptar(clave),
                    perfil=perfil,
                    fecha_creacion=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                )
                db.session.add(user)
        db.session.commit()

    @staticmethod
    def encriptar(codigo):
        return hashlib.sha256(codigo.encode()).hexdigest()

    def crear_usuario(self, usuario_id, nombre, codigo, perfil):
        if perfil not in ["administrador", "capitan", "cajera"]:
            return False, "Perfil inválido"
        if User.query.get(usuario_id):
            return False, "El usuario ya existe"
        user = User(
            id=usuario_id,
            nombre=nombre,
            codigo=self.encriptar(codigo),
            perfil=perfil,
            fecha_creacion=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        )
        db.session.add(user)
        db.session.commit()
        return True, "Usuario creado exitosamente"

    def autenticar(self, usuario_id, codigo):
        user = User.query.get(usuario_id)
        if not user:
            return False, None, "Usuario no encontrado"
        if user.codigo == self.encriptar(codigo):
            usuario = {'nombre': user.nombre, 'perfil': user.perfil, 'fecha_creacion': user.fecha_creacion}
            return True, usuario, "Autenticación exitosa"
        return False, None, "Código incorrecto"

    def listar_usuarios(self):
        usuarios = {}
        for u in User.query.all():
            usuarios[u.id] = {'nombre': u.nombre, 'perfil': u.perfil, 'fecha_creacion': u.fecha_creacion}
        return usuarios

class SistemaTarjetas:
    def __init__(self):
        pass

    def generar_folio_unico(self):
        while True:
            folio = str(uuid.uuid4())[:8].upper()
            if not Tarjeta.query.get(folio):
                return folio

    def crear_tarjeta(self, monto_inicial, titular=""):
        folio = self.generar_folio_unico()
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        tarjeta = Tarjeta(
            folio=folio,
            titular=titular,
            saldo=monto_inicial,
            saldo_original=monto_inicial,
            fecha_creacion=fecha,
        )
        db.session.add(tarjeta)
        hist = Historial(
            folio=folio,
            tipo='creacion',
            monto=monto_inicial,
            saldo_tras_operacion=monto_inicial,
            fecha=fecha,
            descripcion='Tarjeta creada',
        )
        db.session.add(hist)
        db.session.commit()
        return folio

    def descontar_saldo(self, folio, monto, usuario_id, perfil, descripcion="Compra"):
        if perfil not in ["administrador", "capitan"]:
            return False, "Permiso denegado"
        tarjeta = Tarjeta.query.get(folio)
        if not tarjeta:
            return False, "Folio no encontrado"
        if monto <= 0:
            return False, "Monto inválido"
        if tarjeta.saldo < monto:
            return False, f"Saldo insuficiente. Saldo actual: ${tarjeta.saldo:.2f}"
        tarjeta.saldo -= monto
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        hist = Historial(
            folio=folio,
            tipo='descuento',
            monto=monto,
            saldo_tras_operacion=tarjeta.saldo,
            fecha=fecha,
            descripcion=descripcion,
            usuario=usuario_id,
        )
        db.session.add(hist)
        db.session.commit()
        return True, f"Descuento realizado. Saldo: ${tarjeta.saldo:.2f}"

    def recargar_saldo(self, folio, monto, usuario_id, descripcion="Recarga"):
        tarjeta = Tarjeta.query.get(folio)
        if not tarjeta:
            return False, "Folio no encontrado"
        if monto <= 0:
            return False, "Monto inválido"
        tarjeta.saldo += monto
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        hist = Historial(
            folio=folio,
            tipo='recarga',
            monto=monto,
            saldo_tras_operacion=tarjeta.saldo,
            fecha=fecha,
            descripcion=descripcion,
            usuario=usuario_id,
        )
        db.session.add(hist)
        db.session.commit()
        return True, f"Recarga realizada. Saldo: ${tarjeta.saldo:.2f}"

    def consultar_saldo(self, folio):
        tarjeta = Tarjeta.query.get(folio)
        if not tarjeta:
            return None, "Folio no encontrado"
        return {
            'folio': tarjeta.folio,
            'titular': tarjeta.titular,
            'saldo': tarjeta.saldo,
            'saldo_original': tarjeta.saldo_original,
            'fecha_creacion': tarjeta.fecha_creacion,
        }, None

    def listar_tarjetas(self):
        lista = {}
        for t in Tarjeta.query.all():
            lista[t.folio] = {
                'folio': t.folio,
                'titular': t.titular,
                'saldo': t.saldo,
                'fecha_creacion': t.fecha_creacion,
            }
        return lista

    def ver_historial(self, folio):
        tarjeta = Tarjeta.query.get(folio)
        if not tarjeta:
            return None, "Folio no encontrado"
        items = []
        for h in Historial.query.filter_by(folio=folio).order_by(Historial.id.desc()).all():
            items.append({
                'tipo': h.tipo,
                'monto': h.monto,
                'saldo_tras_operacion': h.saldo_tras_operacion,
                'fecha': h.fecha,
                'descripcion': h.descripcion,
                'usuario': h.usuario,
            })
        return items, None

    def eliminar_tarjeta(self, folio, perfil):
        if perfil != 'administrador':
            return False, 'Permiso denegado'
        tarjeta = Tarjeta.query.get(folio)
        if not tarjeta:
            return False, 'Folio no encontrado'
        Historial.query.filter_by(folio=folio).delete()
        db.session.delete(tarjeta)
        db.session.commit()
        return True, 'Tarjeta eliminada'


# create tables and default data
with app.app_context():
    db.create_all()
    # instantiate systems (they'll insert defaults)
    sistema_usuarios = SistemaUsuarios()
    sistema_tarjetas = SistemaTarjetas()


# Decorador para verificar sesión
def login_requerido(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'usuario_id' not in session:
            return jsonify({'error': 'No autenticado'}), 401
        return f(*args, **kwargs)
    return decorated_function


# ==================== RUTAS DE AUTENTICACIÓN ====================

@app.route('/')
def index():
    if 'usuario_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/login')
def login():
    return render_template('login.html')


@app.route('/api/login', methods=['POST'])
def api_login():
    datos = request.json
    usuario_id = datos.get('usuario_id', '').strip()
    codigo = datos.get('codigo', '').strip()
    
    autenticado, usuario, mensaje = sistema_usuarios.autenticar(usuario_id, codigo)
    
    if autenticado:
        session['usuario_id'] = usuario_id
        session['nombre'] = usuario['nombre']
        session['perfil'] = usuario['perfil']
        return jsonify({
            'success': True,
            'mensaje': 'Autenticación exitosa',
            'usuario': usuario['nombre'],
            'perfil': usuario['perfil']
        })
    
    return jsonify({
        'success': False,
        'mensaje': mensaje
    }), 401


@app.route('/api/logout', methods=['POST'])
def api_logout():
    session.clear()
    return jsonify({'success': True, 'mensaje': 'Sesión cerrada'})


@app.route('/dashboard')
@login_requerido
def dashboard():
    return render_template('dashboard.html')


# ==================== RUTAS DE API ====================

@app.route('/api/perfil')
@login_requerido
def get_perfil():
    return jsonify({
        'usuario_id': session['usuario_id'],
        'nombre': session['nombre'],
        'perfil': session['perfil']
    })


@app.route('/api/tarjetas/crear', methods=['POST'])
@login_requerido
def crear_tarjeta():
    datos = request.json
    monto = datos.get('monto', 0)
    titular = datos.get('titular', '')
    
    try:
        monto = float(monto)
        if monto < 0:
            return jsonify({'success': False, 'error': 'Monto inválido'}), 400
        
        folio = sistema_tarjetas.crear_tarjeta(monto, titular)
        return jsonify({
            'success': True,
            'mensaje': 'Tarjeta creada',
            'folio': folio,
            'saldo': monto
        })
    except ValueError:
        return jsonify({'success': False, 'error': 'Monto inválido'}), 400


@app.route('/api/tarjetas/consultar/<folio>')
@login_requerido
def consultar_tarjeta(folio):
    tarjeta, error = sistema_tarjetas.consultar_saldo(folio.upper())
    
    if error:
        return jsonify({'success': False, 'error': error}), 404
    
    return jsonify({
        'success': True,
        'folio': tarjeta['folio'],
        'titular': tarjeta['titular'],
        'saldo': tarjeta['saldo'],
        'saldo_original': tarjeta['saldo_original'],
        'fecha_creacion': tarjeta['fecha_creacion']
    })


@app.route('/api/tarjetas/listar')
@login_requerido
def listar_tarjetas_api():
    tarjetas = sistema_tarjetas.listar_tarjetas()
    lista = []
    
    for folio, datos in tarjetas.items():
        lista.append({
            'folio': datos['folio'],
            'titular': datos['titular'],
            'saldo': datos['saldo'],
            'fecha_creacion': datos['fecha_creacion']
        })
    
    return jsonify({
        'success': True,
        'tarjetas': lista,
        'total': len(lista)
    })


@app.route('/api/tarjetas/descontar', methods=['POST'])
@login_requerido
def descontar_tarjeta():
    datos = request.json
    folio = datos.get('folio', '').strip().upper()
    monto = datos.get('monto', 0)
    descripcion = datos.get('descripcion', 'Compra')
    
    usuario_id = session['usuario_id']
    perfil = session['perfil']
    
    try:
        monto = float(monto)
        exito, mensaje = sistema_tarjetas.descontar_saldo(folio, monto, usuario_id, perfil, descripcion)
        
        if exito:
            return jsonify({'success': True, 'mensaje': mensaje})
        else:
            return jsonify({'success': False, 'error': mensaje}), 403
    except ValueError:
        return jsonify({'success': False, 'error': 'Monto inválido'}), 400


@app.route('/api/tarjetas/recargar', methods=['POST'])
@login_requerido
def recargar_tarjeta():
    datos = request.json
    folio = datos.get('folio', '').strip().upper()
    monto = datos.get('monto', 0)
    descripcion = datos.get('descripcion', 'Recarga')
    
    usuario_id = session['usuario_id']
    
    try:
        monto = float(monto)
        exito, mensaje = sistema_tarjetas.recargar_saldo(folio, monto, usuario_id, descripcion)
        
        if exito:
            return jsonify({'success': True, 'mensaje': mensaje})
        else:
            return jsonify({'success': False, 'error': mensaje}), 400
    except ValueError:
        return jsonify({'success': False, 'error': 'Monto inválido'}), 400


@app.route('/api/tarjetas/historial/<folio>')
@login_requerido
def obtener_historial(folio):
    historial, error = sistema_tarjetas.ver_historial(folio.upper())
    
    if error:
        return jsonify({'success': False, 'error': error}), 404
    
    return jsonify({
        'success': True,
        'historial': historial
    })


@app.route('/api/tarjetas/eliminar/<folio>', methods=['DELETE'])
@login_requerido
def eliminar_tarjeta(folio):
    perfil = session['perfil']
    exito, mensaje = sistema_tarjetas.eliminar_tarjeta(folio.upper(), perfil)
    
    if exito:
        return jsonify({'success': True, 'mensaje': mensaje})
    else:
        return jsonify({'success': False, 'error': mensaje}), 403


# ==================== RUTAS DE ADMINISTRACIÓN ====================

@app.route('/api/usuarios/listar')
@login_requerido
def listar_usuarios_api():
    perfil = session['perfil']
    if perfil != "administrador":
        return jsonify({'success': False, 'error': 'Permiso denegado'}), 403
    
    usuarios = sistema_usuarios.listar_usuarios()
    lista = []
    
    for uid, datos in usuarios.items():
        lista.append({
            'id': uid,
            'nombre': datos['nombre'],
            'perfil': datos['perfil'],
            'fecha_creacion': datos['fecha_creacion']
        })
    
    return jsonify({
        'success': True,
        'usuarios': lista,
        'total': len(lista)
    })


@app.route('/api/usuarios/crear', methods=['POST'])
@login_requerido
def crear_usuario():
    perfil = session['perfil']
    if perfil != "administrador":
        return jsonify({'success': False, 'error': 'Permiso denegado'}), 403
    
    datos = request.json
    usuario_id = datos.get('usuario_id', '').strip()
    nombre = datos.get('nombre', '').strip()
    codigo = datos.get('codigo', '').strip()
    perfil_nuevo = datos.get('perfil', '').strip()
    
    exito, mensaje = sistema_usuarios.crear_usuario(usuario_id, nombre, codigo, perfil_nuevo)
    
    if exito:
        return jsonify({'success': True, 'mensaje': mensaje})
    else:
        return jsonify({'success': False, 'error': mensaje}), 400


if __name__ == '__main__':
    app.run(debug=True, port=5000)
