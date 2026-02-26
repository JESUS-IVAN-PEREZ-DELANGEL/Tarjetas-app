// Cargar información del perfil al iniciar
document.addEventListener('DOMContentLoaded', async () => {
    await cargarPerfil();
    await listarTarjetas();
});

// Cargar perfil del usuario
async function cargarPerfil() {
    try {
        const response = await fetch('/api/perfil');
        
        if (!response.ok) {
            window.location.href = '/login';
            return;
        }
        
        const data = await response.json();
        
        // Mostrar información del usuario
        document.getElementById('usuario-info').textContent = 
            `👤 ${data.nombre} (${data.perfil.toUpperCase()})`;
        
        // Mostrar botones según perfil
        if (data.perfil === 'administrador' || data.perfil === 'capitan') {
            document.getElementById('btn-descontar').style.display = 'block';
        }
        
        if (data.perfil === 'administrador') {
            document.getElementById('btn-admin').style.display = 'block';
        }
    } catch (error) {
        window.location.href = '/login';
    }
}

// Cambiar de tab
function mostrarTab(tabId) {
    // Ocultar todos los tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Desactivar todos los botones del menú
    document.querySelectorAll('.menu-item').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Mostrar el tab seleccionado
    document.getElementById(tabId).classList.add('active');
    
    // Activar el botón correspondiente
    event.target.classList.add('active');
    
    // Cargar datos si es necesario
    if (tabId === 'tarjetas') {
        listarTarjetas();
    } else if (tabId === 'admin') {
        listarUsuarios();
    }
}

// ==================== TARJETAS ====================

// Listar todas las tarjetas
async function listarTarjetas() {
    try {
        const response = await fetch('/api/tarjetas/listar');
        const data = await response.json();
        
        const container = document.getElementById('lista-tarjetas');
        
        if (!data.success || data.total === 0) {
            container.innerHTML = '<p class="loading">No hay tarjetas registradas</p>';
            return;
        }
        
        let html = `
            <table>
                <thead>
                    <tr>
                        <th>Folio</th>
                        <th>Titular</th>
                        <th>Saldo Actual</th>
                        <th>Fecha de Creación</th>
                        <th>Acciones</th>
                    </tr>
                </thead>
                <tbody>
        `;
        
        data.tarjetas.forEach(tarjeta => {
            html += `
                <tr>
                    <td><strong>${tarjeta.folio}</strong></td>
                    <td>${tarjeta.titular || 'Sin especificar'}</td>
                    <td><strong style="color: #16a34a;">$${tarjeta.saldo.toFixed(2)}</strong></td>
                    <td>${tarjeta.fecha_creacion}</td>
                    <td>
                        <button class="btn-action" onclick="verHistorial('${tarjeta.folio}')">📊 Historial</button>
                    </td>
                </tr>
            `;
        });
        
        html += `
                </tbody>
            </table>
        `;
        
        container.innerHTML = html;
    } catch (error) {
        console.error('Error:', error);
    }
}

// Crear tarjeta
async function crearTarjeta(event) {
    event.preventDefault();
    
    const monto = document.getElementById('monto-crear').value;
    const titular = document.getElementById('titular').value;
    const mensaje = document.getElementById('mensaje-crear');
    
    try {
        const response = await fetch('/api/tarjetas/crear', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                monto: monto,
                titular: titular
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            mensaje.className = 'mensaje exito';
            mensaje.innerHTML = `✅ ${data.mensaje}<br><strong>Folio: ${data.folio}</strong><br>Saldo: $${data.saldo.toFixed(2)}`;
            document.querySelector('#crear form').reset();
            
            setTimeout(() => {
                listarTarjetas();
                mostrarTab('tarjetas');
            }, 2000);
        } else {
            mensaje.className = 'mensaje error';
            mensaje.textContent = '❌ ' + data.error;
        }
    } catch (error) {
        mensaje.className = 'mensaje error';
        mensaje.textContent = '❌ Error en la operación';
    }
}

// Consultar tarjeta
async function consultarTarjeta(event) {
    event.preventDefault();
    
    const folio = document.getElementById('folio-consulta').value.trim().toUpperCase();
    const container = document.getElementById('resultado-consulta');
    
    try {
        const response = await fetch(`/api/tarjetas/consultar/${folio}`);
        const data = await response.json();
        
        if (data.success) {
            const html = `
                <div class="info-card">
                    <div class="info-item">
                        <label>Folio:</label>
                        <value>${data.folio}</value>
                    </div>
                    <div class="info-item">
                        <label>Titular:</label>
                        <value>${data.titular || 'Sin especificar'}</value>
                    </div>
                    <div class="info-item">
                        <label>Saldo Actual:</label>
                        <value style="color: #16a34a;">$${data.saldo.toFixed(2)}</value>
                    </div>
                    <div class="info-item">
                        <label>Saldo Original:</label>
                        <value>$${data.saldo_original.toFixed(2)}</value>
                    </div>
                    <div class="info-item" style="grid-column: 1 / -1;">
                        <label>Fecha de Creación:</label>
                        <value>${data.fecha_creacion}</value>
                    </div>
                </div>
                <button class="btn-primary" style="margin-top: 20px;" onclick="verHistorial('${folio}')">
                    📊 Ver Historial
                </button>
            `;
            container.innerHTML = html;
        } else {
            container.innerHTML = `<div class="mensaje error">❌ ${data.error}</div>`;
        }
    } catch (error) {
        container.innerHTML = '<div class="mensaje error">❌ Error en la consulta</div>';
    }
}

// Ver historial
async function verHistorial(folio) {
    try {
        const response = await fetch(`/api/tarjetas/historial/${folio}`);
        const data = await response.json();
        
        if (!data.success) {
            alert('❌ Error: ' + data.error);
            return;
        }
        
        let html = `<h3>📊 Historial de Transacciones - ${folio}</h3>`;
        html += '<div style="overflow-x: auto;">';
        html += `
            <table style="margin-top: 20px;">
                <thead>
                    <tr>
                        <th>Tipo</th>
                        <th>Monto</th>
                        <th>Saldo Tras Operación</th>
                        <th>Fecha</th>
                        <th>Descripción</th>
                        <th>Usuario</th>
                    </tr>
                </thead>
                <tbody>
        `;
        
        data.historial.forEach(tx => {
            html += `
                <tr>
                    <td><strong>${tx.tipo.toUpperCase()}</strong></td>
                    <td style="color: ${tx.tipo === 'recarga' ? '#16a34a' : '#dc2626'};">$${tx.monto.toFixed(2)}</td>
                    <td>$${tx.saldo_tras_operacion.toFixed(2)}</td>
                    <td>${tx.fecha}</td>
                    <td>${tx.descripcion}</td>
                    <td>${tx.usuario || '-'}</td>
                </tr>
            `;
        });
        
        html += `
                </tbody>
            </table>
            </div>
        `;
        
        // Mostrar en modal o nueva ventana
        const mensajeDiv = document.getElementById('resultado-consulta');
        if (!mensajeDiv.parentElement.querySelector('.modal')) {
            const modal = document.createElement('div');
            modal.className = 'modal';
            modal.style.cssText = `
                position: fixed;
                top: 0;
                left: 0;
                right: 0;
                bottom: 0;
                background: rgba(0,0,0,0.7);
                display: flex;
                justify-content: center;
                align-items: center;
                z-index: 1000;
            `;
            
            modal.innerHTML = `
                <div style="
                    background: white;
                    padding: 30px;
                    border-radius: 12px;
                    max-width: 900px;
                    max-height: 80vh;
                    overflow-y: auto;
                    width: 95%;
                ">
                    ${html}
                    <button class="btn-primary" style="margin-top: 20px;" onclick="this.closest('.modal').remove()">Cerrar</button>
                </div>
            `;
            
            document.body.appendChild(modal);
        }
    } catch (error) {
        alert('❌ Error al cargar el historial');
    }
}

// Recargar tarjeta
async function recargarTarjeta(event) {
    event.preventDefault();
    
    const folio = document.getElementById('folio-recarga').value.trim().toUpperCase();
    const monto = document.getElementById('monto-recarga').value;
    const descripcion = document.getElementById('desc-recarga').value || 'Recarga';
    const mensaje = document.getElementById('mensaje-recarga');
    
    try {
        const response = await fetch('/api/tarjetas/recargar', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                folio: folio,
                monto: monto,
                descripcion: descripcion
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            mensaje.className = 'mensaje exito';
            mensaje.textContent = '✅ ' + data.mensaje;
            document.querySelector('#recargar form').reset();
            
            setTimeout(() => {
                listarTarjetas();
            }, 1500);
        } else {
            mensaje.className = 'mensaje error';
            mensaje.textContent = '❌ ' + data.error;
        }
    } catch (error) {
        mensaje.className = 'mensaje error';
        mensaje.textContent = '❌ Error en la operación';
    }
}

// Descontar de tarjeta
async function descontarTarjeta(event) {
    event.preventDefault();
    
    const folio = document.getElementById('folio-descuento').value.trim().toUpperCase();
    const monto = document.getElementById('monto-descuento').value;
    const descripcion = document.getElementById('desc-descuento').value || 'Compra';
    const mensaje = document.getElementById('mensaje-descuento');
    
    try {
        const response = await fetch('/api/tarjetas/descontar', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                folio: folio,
                monto: monto,
                descripcion: descripcion
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            mensaje.className = 'mensaje exito';
            mensaje.textContent = '✅ ' + data.mensaje;
            document.querySelector('#descontar form').reset();
            
            setTimeout(() => {
                listarTarjetas();
            }, 1500);
        } else {
            mensaje.className = 'mensaje error';
            mensaje.textContent = '❌ ' + data.error;
        }
    } catch (error) {
        mensaje.className = 'mensaje error';
        mensaje.textContent = '❌ ' + error.message;
    }
}

// ==================== ADMINISTRACIÓN ====================

// Listar usuarios
async function listarUsuarios() {
    try {
        const response = await fetch('/api/usuarios/listar');
        
        if (!response.ok) {
            document.getElementById('lista-usuarios').innerHTML = 
                '<div class="mensaje error">❌ Permiso denegado</div>';
            return;
        }
        
        const data = await response.json();
        
        if (!data.success || data.total === 0) {
            document.getElementById('lista-usuarios').innerHTML = 
                '<p class="loading">No hay usuarios registrados</p>';
            return;
        }
        
        let html = `
            <table style="margin-top: 20px;">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Nombre</th>
                        <th>Perfil</th>
                        <th>Fecha de Creación</th>
                    </tr>
                </thead>
                <tbody>
        `;
        
        data.usuarios.forEach(usuario => {
            html += `
                <tr>
                    <td><strong>${usuario.id}</strong></td>
                    <td>${usuario.nombre}</td>
                    <td>
                        <span style="
                            padding: 5px 10px;
                            border-radius: 5px;
                            background: ${usuario.perfil === 'administrador' ? '#fee2e2' : usuario.perfil === 'capitan' ? '#fef3c7' : '#e0e7ff'};
                            color: ${usuario.perfil === 'administrador' ? '#991b1b' : usuario.perfil === 'capitan' ? '#92400e' : '#3730a3'};
                            font-weight: 600;
                        ">
                            ${usuario.perfil.toUpperCase()}
                        </span>
                    </td>
                    <td>${usuario.fecha_creacion}</td>
                </tr>
            `;
        });
        
        html += `
                </tbody>
            </table>
        `;
        
        document.getElementById('lista-usuarios').innerHTML = html;
    } catch (error) {
        console.error('Error:', error);
    }
}

// Crear usuario
async function crearUsuario(event) {
    event.preventDefault();
    
    const usuario_id = document.getElementById('user-id').value.trim();
    const nombre = document.getElementById('user-nombre').value.trim();
    const codigo = document.getElementById('user-codigo').value;
    const perfil = document.getElementById('user-perfil').value;
    const mensaje = document.getElementById('mensaje-usuario');
    
    try {
        const response = await fetch('/api/usuarios/crear', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                usuario_id: usuario_id,
                nombre: nombre,
                codigo: codigo,
                perfil: perfil
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            mensaje.className = 'mensaje exito';
            mensaje.textContent = '✅ ' + data.mensaje;
            document.querySelector('#admin form').reset();
            
            setTimeout(() => {
                listarUsuarios();
            }, 1500);
        } else {
            mensaje.className = 'mensaje error';
            mensaje.textContent = '❌ ' + data.error;
        }
    } catch (error) {
        mensaje.className = 'mensaje error';
        mensaje.textContent = '❌ Error en la operación';
    }
}

// Logout
async function logout() {
    try {
        await fetch('/api/logout', { method: 'POST' });
        window.location.href = '/login';
    } catch (error) {
        window.location.href = '/login';
    }
}

// Agregar estilos dinámicos para botones de acción
const style = document.createElement('style');
style.textContent = `
    .btn-action {
        padding: 6px 12px;
        background-color: #2563eb;
        color: white;
        border: none;
        border-radius: 5px;
        cursor: pointer;
        font-size: 0.9em;
        font-weight: 600;
        transition: all 0.3s;
    }
    
    .btn-action:hover {
        background-color: #1e40af;
        transform: translateY(-2px);
    }
`;
document.head.appendChild(style);
