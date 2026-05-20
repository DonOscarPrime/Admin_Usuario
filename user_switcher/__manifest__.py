# -*- coding: utf-8 -*-
{
    'name': 'SDV_Intercambio de Usuarios Admin',
    'version': '17.0.1.0.0',
    'summary': 'Permite al administrador acceder como cualquier usuario sin contraseña',
    'description': """
        Módulo de impersonación de usuarios para Odoo 17.
        
        Funcionalidades:
        - El administrador puede acceder al perfil de cualquier usuario con un solo clic
        - No se requieren credenciales del usuario objetivo
        - Botón "Volver al admin" para regresar a la sesión original
        - Registro de auditoría de todas las impersonaciones
        - Solo accesible por usuarios con el grupo 'base.group_system'
    """,
    'author': 'SmallTec',
    'category': 'Administration',
    'depends': ['base', 'web', 'mail'],
    'data': [
        'security/ir.model.access.csv',
        'security/security.xml',
        'views/user_switcher_log_views.xml',
        'views/res_users_views.xml',
        'views/menu_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'user_switcher/static/src/css/user_switcher.css',
            'user_switcher/static/src/xml/user_switcher_banner.xml',
            'user_switcher/static/src/js/user_switcher_action.js',
            'user_switcher/static/src/js/user_switcher_service.js',
            'user_switcher/static/src/js/user_switcher_banner.js',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
