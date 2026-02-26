import json
import uuid
from datetime import datetime
import os
import hashlib

# Archivos para almacenar datos
ARCHIVO_TARJETAS = "tarjetas.json"
ARCHIVO_USUARIOS = "usuarios.json"

class SistemaUsuarios:
    def __init__(self):
        self.usuarios = self.cargar_usuarios()
    
    def cargar_usuarios(self):
        """Carga los usuarios desde el archivo JSON"""
        if os.path.exists(ARCHIVO_USUARIOS):
            with open(ARCHIVO_USUARIOS, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # Crear usuarios por defecto
            usuarios_defecto = {
                "admin": {
                    "nombre": "Administrador",
                    "codigo": self.encriptar("admin123"),
                    "perfil": "administrador",
                    "fecha_creacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                },
                "capitan": {
                    "nombre": "Capitán",
                    "codigo": self.encriptar("capitan123"),
                    "perfil": "capitan",
                    "fecha_creacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                },
                "cajera": {
                    "nombre": "Cajera",
                    "codigo": self.encriptar("cajera123"),
                    "perfil": "cajera",
                    "fecha_creacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
            }
            self.guardar_usuarios(usuarios_defecto)
            return usuarios_defecto
    
    def guardar_usuarios(self, usuarios=None):
        """Guarda los usuarios en el archivo JSON"""
        if usuarios is None:
            usuarios = self.usuarios
        with open(ARCHIVO_USUARIOS, 'w', encoding='utf-8') as f:
            json.dump(usuarios, f, indent=4, ensure_ascii=False)
    
    @staticmethod
    def encriptar(codigo):
        """Encripta un código usando SHA256"""
        return hashlib.sha256(codigo.encode()).hexdigest()
    
    def crear_usuario(self, usuario_id, nombre, codigo, perfil):
        """Crea un nuevo usuario (solo administrador)"""
        if usuario_id in self.usuarios:
            return False, "❌ El usuario ya existe"
        
        if perfil not in ["administrador", "capitan", "cajera"]:
            return False, "❌ Perfil inválido"
        
        self.usuarios[usuario_id] = {
            "nombre": nombre,
            "codigo": self.encriptar(codigo),
            "perfil": perfil,
            "fecha_creacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.guardar_usuarios()
        return True, f"✅ Usuario {usuario_id} creado con perfil {perfil}"
    
    def autenticar(self, usuario_id, codigo):
        """Autentica un usuario"""
        if usuario_id not in self.usuarios:
            return False, None, "❌ Usuario no encontrado"
        
        usuario = self.usuarios[usuario_id]
        if usuario["codigo"] == self.encriptar(codigo):
            return True, usuario, f"✅ Bienvenido {usuario['nombre']}! Perfil: {usuario['perfil'].upper()}"
        else:
            return False, None, "❌ Código incorrecto"
    
    def listar_usuarios(self):
        """Lista todos los usuarios"""
        if not self.usuarios:
            return "No hay usuarios registrados"
        
        info = "\n" + "="*70 + "\n"
        info += "👥 USUARIOS REGISTRADOS\n"
        info += "="*70 + "\n"
        
        for uid, datos in self.usuarios.items():
            info += f"\nID: {uid}\n"
            info += f"Nombre: {datos['nombre']}\n"
            info += f"Perfil: {datos['perfil'].upper()}\n"
            info += f"Creado: {datos['fecha_creacion']}\n"
        
        info += "\n" + "="*70
        return info


class SistemaTarjetas:
    def __init__(self):
        self.tarjetas = self.cargar_tarjetas()
    
    def cargar_tarjetas(self):
        """Carga las tarjetas desde el archivo JSON"""
        if os.path.exists(ARCHIVO_TARJETAS):
            with open(ARCHIVO_TARJETAS, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def guardar_tarjetas(self):
        """Guarda las tarjetas en el archivo JSON"""
        with open(ARCHIVO_TARJETAS, 'w', encoding='utf-8') as f:
            json.dump(self.tarjetas, f, indent=4, ensure_ascii=False)
    
    def generar_folio_unico(self):
        """Genera un folio único para cada tarjeta"""
        while True:
            folio = str(uuid.uuid4())[:8].upper()
            if folio not in self.tarjetas:
                return folio
    
    def crear_tarjeta(self, monto_inicial, titular=""):
        """Crea una nueva tarjeta de regalo"""
        folio = self.generar_folio_unico()
        
        self.tarjetas[folio] = {
            "folio": folio,
            "titular": titular,
            "saldo": monto_inicial,
            "saldo_original": monto_inicial,
            "fecha_creacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "historial": [
                {
                    "tipo": "creacion",
                    "monto": monto_inicial,
                    "saldo_tras_operacion": monto_inicial,
                    "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "descripcion": "Tarjeta creada"
                }
            ]
        }
        
        self.guardar_tarjetas()
        return folio
    
    def descontar_saldo(self, folio, monto, usuario_id, perfil, descripcion="Compra"):
        """Descuenta un monto de la tarjeta (solo Capitán y Administrador)"""
        
        # Validar permisos
        if perfil not in ["administrador", "capitan"]:
            return False, "❌ Permiso denegado. Solo capitanes y administradores pueden descontar montos."
        
        if folio not in self.tarjetas:
            return False, "❌ Folio no encontrado"
        
        tarjeta = self.tarjetas[folio]
        
        if monto <= 0:
            return False, "❌ El monto debe ser mayor a 0"
        
        if tarjeta["saldo"] < monto:
            return False, f"❌ Saldo insuficiente. Saldo actual: ${tarjeta['saldo']:.2f}"
        
        tarjeta["saldo"] -= monto
        tarjeta["historial"].append({
            "tipo": "descuento",
            "monto": monto,
            "saldo_tras_operacion": tarjeta["saldo"],
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "descripcion": descripcion,
            "usuario": usuario_id
        })
        
        self.guardar_tarjetas()
        return True, f"✅ Descuento de ${monto:.2f} realizado por {usuario_id}. Saldo actual: ${tarjeta['saldo']:.2f}"
    
    def recargar_saldo(self, folio, monto, usuario_id, descripcion="Recarga"):
        """Recarga saldo a una tarjeta (todos pueden recargar)"""
        if folio not in self.tarjetas:
            return False, "❌ Folio no encontrado"
        
        tarjeta = self.tarjetas[folio]
        
        if monto <= 0:
            return False, "❌ El monto debe ser mayor a 0"
        
        tarjeta["saldo"] += monto
        tarjeta["historial"].append({
            "tipo": "recarga",
            "monto": monto,
            "saldo_tras_operacion": tarjeta["saldo"],
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "descripcion": descripcion,
            "usuario": usuario_id
        })
        
        self.guardar_tarjetas()
        return True, f"✅ Recarga de ${monto:.2f} realizada. Saldo actual: ${tarjeta['saldo']:.2f}"
    
    def consultar_saldo(self, folio):
        """Consulta el saldo de una tarjeta"""
        if folio not in self.tarjetas:
            return None, "❌ Folio no encontrado"
        
        tarjeta = self.tarjetas[folio]
        return tarjeta, None
    
    def listar_tarjetas(self):
        """Lista todas las tarjetas"""
        if not self.tarjetas:
            return "No hay tarjetas registradas"
        
        info = "\n" + "="*60 + "\n"
        info += "📋 TARJETAS REGISTRADAS\n"
        info += "="*60 + "\n"
        
        for folio, datos in self.tarjetas.items():
            info += f"\nFolio: {folio}\n"
            info += f"Titular: {datos['titular'] if datos['titular'] else 'Sin especificar'}\n"
            info += f"Saldo: ${datos['saldo']:.2f}\n"
            info += f"Creada: {datos['fecha_creacion']}\n"
        
        info += "\n" + "="*60
        return info
    
    def ver_historial(self, folio):
        """Muestra el historial de transacciones de una tarjeta"""
        if folio not in self.tarjetas:
            return "❌ Folio no encontrado"
        
        tarjeta = self.tarjetas[folio]
        info = "\n" + "="*60 + "\n"
        info += f"📊 HISTORIAL - FOLIO: {folio}\n"
        info += f"Titular: {tarjeta['titular'] if tarjeta['titular'] else 'Sin especificar'}\n"
        info += f"Saldo Actual: ${tarjeta['saldo']:.2f}\n"
        info += "="*60 + "\n"
        
        for transaccion in tarjeta["historial"]:
            info += f"\n[{transaccion['tipo'].upper()}]\n"
            info += f"Monto: ${transaccion['monto']:.2f}\n"
            info += f"Saldo tras operación: ${transaccion['saldo_tras_operacion']:.2f}\n"
            info += f"Fecha: {transaccion['fecha']}\n"
            info += f"Descripción: {transaccion['descripcion']}\n"
            if "usuario" in transaccion:
                info += f"Usuario: {transaccion['usuario']}\n"
            info += "-"*60
        
        return info
    
    def eliminar_tarjeta(self, folio, perfil):
        """Elimina una tarjeta del sistema (solo administrador)"""
        if perfil != "administrador":
            return False, "❌ Permiso denegado. Solo administradores pueden eliminar tarjetas."
        
        if folio not in self.tarjetas:
            return False, "❌ Folio no encontrado"
        
        del self.tarjetas[folio]
        self.guardar_tarjetas()
        return True, f"✅ Tarjeta {folio} eliminada"


def iniciar_sesion(sistema_usuarios):
    """Maneja el login del usuario"""
    print("\n" + "="*70)
    print("🔐 INICIAR SESIÓN - SISTEMA DE TARJETAS DE REGALO")
    print("="*70)
    print("\n⚠️  Usuarios de prueba:")
    print("   - admin / admin123 (Administrador)")
    print("   - capitan / capitan123 (Capitán)")
    print("   - cajera / cajera123 (Cajera)")
    print("="*70)
    
    while True:
        usuario_id = input("\n👤 Usuario: ").strip()
        codigo = input("🔑 Código: ").strip()
        
        autenticado, usuario, mensaje = sistema_usuarios.autenticar(usuario_id, codigo)
        print(mensaje)
        
        if autenticado:
            return usuario_id, usuario
        
        reintentar = input("\n¿Deseas intentar de nuevo? (s/n): ").strip().lower()
        if reintentar != "s":
            print("❌ Sesión cancelada")
            return None, None


def menu_principal(usuario_id, usuario, sistema_usuarios, sistema_tarjetas):
    """Menú principal del sistema según el perfil"""
    
    while True:
        perfil = usuario["perfil"]
        print("\n" + "="*70)
        print(f"🎁 SISTEMA DE TARJETAS DE REGALO - {usuario['nombre'].upper()}")
        print(f"👤 Perfil: {perfil.upper()} | Usuario: {usuario_id}")
        print("="*70)
        
        print("\n📋 OPERACIONES DISPONIBLES:")
        print("1. 🆕 Crear nueva tarjeta")
        print("2. 💳 Consultar saldo")
        print("3. 📋 Listar todas las tarjetas")
        print("4. 📊 Ver historial de transacciones")
        print("5. 🔄 Recargar saldo")
        
        # Opciones según perfil
        if perfil in ["administrador", "capitan"]:
            print("6. 💰 Descontar saldo (Realizar compra) - PRIVILEGIO")
        
        if perfil == "administrador":
            print("7. 👥 Crear nuevo usuario - ADMIN")
            print("8. 📝 Listar usuarios - ADMIN")
            print("9. 🗑️  Eliminar tarjeta - ADMIN")
        
        print("0. 🚪 Cerrar sesión y salir")
        print("="*70)
        
        opcion = input("\nSelecciona una opción: ").strip()
        
        if opcion == "1":
            print("\n--- CREAR NUEVA TARJETA ---")
            try:
                monto = float(input("Monto inicial de la tarjeta: $"))
                if monto < 0:
                    print("❌ El monto debe ser positivo")
                    continue
                titular = input("Nombre del titular (opcional): ").strip()
                
                folio = sistema_tarjetas.crear_tarjeta(monto, titular)
                print(f"\n✅ Tarjeta creada exitosamente!")
                print(f"📌 Folio: {folio}")
                print(f"💰 Saldo: ${monto:.2f}")
            except ValueError:
                print("❌ Monto inválido. Intenta de nuevo.")
        
        elif opcion == "2":
            print("\n--- CONSULTAR SALDO ---")
            folio = input("Ingresa el folio de la tarjeta: ").strip().upper()
            tarjeta, error = sistema_tarjetas.consultar_saldo(folio)
            
            if error:
                print(error)
            else:
                print(f"\n✅ Información de la tarjeta:")
                print(f"Folio: {tarjeta['folio']}")
                print(f"Titular: {tarjeta['titular'] if tarjeta['titular'] else 'Sin especificar'}")
                print(f"Saldo: ${tarjeta['saldo']:.2f}")
                print(f"Creada: {tarjeta['fecha_creacion']}")
        
        elif opcion == "3":
            print(sistema_tarjetas.listar_tarjetas())
        
        elif opcion == "4":
            print("\n--- VER HISTORIAL ---")
            folio = input("Ingresa el folio de la tarjeta: ").strip().upper()
            print(sistema_tarjetas.ver_historial(folio))
        
        elif opcion == "5":
            print("\n--- RECARGAR SALDO ---")
            folio = input("Ingresa el folio de la tarjeta: ").strip().upper()
            try:
                monto = float(input("Monto a recargar: $"))
                if monto <= 0:
                    print("❌ El monto debe ser mayor a 0")
                    continue
                descripcion = input("Descripción de la recarga (opcional): ").strip()
                descripcion = descripcion if descripcion else "Recarga"
                
                exito, mensaje = sistema_tarjetas.recargar_saldo(folio, monto, usuario_id, descripcion)
                print(mensaje)
            except ValueError:
                print("❌ Monto inválido. Intenta de nuevo.")
        
        elif opcion == "6":
            if perfil in ["administrador", "capitan"]:
                print("\n--- DESCONTAR SALDO (COMPRA) ---")
                folio = input("Ingresa el folio de la tarjeta: ").strip().upper()
                try:
                    monto = float(input("Monto a descontar: $"))
                    if monto <= 0:
                        print("❌ El monto debe ser mayor a 0")
                        continue
                    descripcion = input("Descripción de la compra (opcional): ").strip()
                    descripcion = descripcion if descripcion else "Compra"
                    
                    exito, mensaje = sistema_tarjetas.descontar_saldo(folio, monto, usuario_id, perfil, descripcion)
                    print(mensaje)
                except ValueError:
                    print("❌ Monto inválido. Intenta de nuevo.")
            else:
                print("\n❌ Opción no disponible para tu perfil")
        
        elif opcion == "7":
            if perfil == "administrador":
                print("\n--- CREAR NUEVO USUARIO ---")
                user_id = input("ID del usuario: ").strip()
                nombre = input("Nombre completo: ").strip()
                codigo = input("Código/Contraseña: ").strip()
                
                print("\nPerfil disponibles:")
                print("1. Administrador")
                print("2. Capitán")
                print("3. Cajera")
                
                opcion_perfil = input("Selecciona el perfil (1-3): ").strip()
                perfiles = {"1": "administrador", "2": "capitan", "3": "cajera"}
                
                if opcion_perfil in perfiles:
                    exito, mensaje = sistema_usuarios.crear_usuario(user_id, nombre, codigo, perfiles[opcion_perfil])
                    print(mensaje)
                else:
                    print("❌ Opción de perfil inválida")
            else:
                print("\n❌ Opción no disponible para tu perfil")
        
        elif opcion == "8":
            if perfil == "administrador":
                print(sistema_usuarios.listar_usuarios())
            else:
                print("\n❌ Opción no disponible para tu perfil")
        
        elif opcion == "9":
            if perfil == "administrador":
                print("\n--- ELIMINAR TARJETA ---")
                folio = input("Ingresa el folio de la tarjeta: ").strip().upper()
                confirmacion = input(f"¿Deseas eliminar la tarjeta {folio}? (s/n): ").strip().lower()
                
                if confirmacion == "s":
                    exito, mensaje = sistema_tarjetas.eliminar_tarjeta(folio, perfil)
                    print(mensaje)
                else:
                    print("❌ Operación cancelada")
            else:
                print("\n❌ Opción no disponible para tu perfil")
        
        elif opcion == "0":
            print(f"\n👋 ¡Hasta luego {usuario['nombre']}!")
            break
        
        else:
            print("\n❌ Opción inválida. Intenta de nuevo.")


def main():
    sistema_usuarios = SistemaUsuarios()
    sistema_tarjetas = SistemaTarjetas()
    
    usuario_id, usuario = iniciar_sesion(sistema_usuarios)
    
    if usuario_id:
        menu_principal(usuario_id, usuario, sistema_usuarios, sistema_tarjetas)
    
    print("\n" + "="*70)
    print("Gracias por usar el Sistema de Tarjetas de Regalo")
    print("="*70)


if __name__ == "__main__":
    main()
