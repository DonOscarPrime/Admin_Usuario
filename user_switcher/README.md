# User Switcher - Módulo de Impersonación para Odoo 17

Permite a los administradores del sistema acceder al perfil de cualquier usuario sin necesidad de conocer sus credenciales.

## 🚀 Funcionalidades

- **Acceso con un clic**: Botón "Acceder como este usuario" en el formulario de cada usuario
- **Banner visible**: Indicador naranja en la barra superior mientras se está en modo impersonación
- **Botón de retorno**: "Volver como Admin" para restaurar la sesión original inmediatamente
- **Registro de auditoría**: Todos los accesos quedan registrados con fecha, hora, IP y duración
- **Seguridad**: Solo accesible por usuarios del grupo `base.group_system` (Administradores técnicos)
- **Historial por usuario**: Pestaña en el formulario de usuario con todos los accesos recibidos

## 📁 Estructura del Módulo

```
user_switcher/
├── __manifest__.py
├── __init__.py
├── models/
│   ├── __init__.py
│   ├── res_users.py          # Extensión del modelo de usuarios
│   └── user_switcher_log.py  # Modelo de auditoría
├── controllers/
│   ├── __init__.py
│   └── user_switcher.py      # Rutas HTTP para el cambio de sesión
├── security/
│   ├── security.xml          # Grupos y reglas de acceso
│   └── ir.model.access.csv   # Permisos de modelo
├── views/
│   ├── res_users_views.xml       # Botón en formulario de usuarios
│   ├── user_switcher_log_views.xml # Vistas del log de auditoría
│   └── menu_views.xml            # Menús del módulo
└── static/src/
    ├── css/user_switcher.css          # Estilos
    ├── xml/user_switcher_banner.xml   # Templates OWL
    └── js/
        ├── user_switcher_service.js   # Servicio de impersonación
        └── user_switcher_banner.js    # Componente del banner y acción
```

## 📦 Instalación

1. Copia la carpeta `user_switcher` en el directorio de addons de Odoo:
   ```bash
   cp -r user_switcher /opt/odoo/addons/
   ```

2. Reinicia el servidor Odoo:
   ```bash
   sudo systemctl restart odoo
   ```

3. Activa el modo desarrollador en Odoo: `Ajustes > Activar modo desarrollador`

4. Ve a `Aplicaciones`, busca **"User Switcher"** e instálalo.

## 🔒 Cómo Usar

### Acceder como otro usuario:
1. Ve a `Ajustes > Usuarios y Compañías > Usuarios`
2. Abre el formulario del usuario al que quieres acceder
3. Haz clic en el botón naranja **"🔑 Acceder como este usuario"**
4. Confirma en el diálogo
5. La página se recargará con la sesión del usuario seleccionado

### Volver a tu sesión de admin:
- Haz clic en el botón **"Volver como Admin"** del banner naranja en la barra superior

### Ver el registro de auditoría:
- Ve a `Administración > Impersonación de Usuarios > Registro de Auditoría`

## ⚠️ Consideraciones de Seguridad

- **Solo administradores** con el grupo `base.group_system` pueden usar esta función
- **Todos los accesos quedan registrados** en el log de auditoría con IP y timestamps
- El módulo **no almacena contraseñas** de ningún usuario
- Se recomienda **revisar regularmente** el log de auditoría
- Considera limitar este módulo solo a entornos de desarrollo/staging si no es necesario en producción

## 🔧 Requisitos

- Odoo 17.0
- Python 3.10+
