# -*- coding: utf-8 -*-
import logging
from odoo import http, _
from odoo.http import request
from odoo.exceptions import AccessError

_logger = logging.getLogger(__name__)

SESSION_ORIGINAL_ADMIN_KEY = 'user_switcher_original_admin_id'
SESSION_ORIGINAL_ADMIN_SESSION = 'user_switcher_original_session'
SESSION_LOG_ID = 'user_switcher_log_id'


class UserSwitcherController(http.Controller):

    @http.route('/web/user_switcher/switch', type='json', auth='user', methods=['POST'])
    def switch_to_user(self, target_user_id):
        """
        Cambia la sesión actual al usuario objetivo.
        Solo accesible por administradores del sistema.
        """
        env = request.env

        # Verificar que el usuario actual es administrador del sistema
        if not env.user.has_group('base.group_system'):
            raise AccessError(_('Solo los administradores del sistema pueden usar esta función.'))

        # No permitir impersonarse a uno mismo
        if env.uid == target_user_id:
            return {'error': _('No puedes impersonarte a ti mismo.')}

        # Verificar que el usuario objetivo existe y está activo
        target_user = env['res.users'].sudo().browse(target_user_id)
        if not target_user.exists() or not target_user.active:
            return {'error': _('Usuario no encontrado o inactivo.')}

        # Guardar datos de sesión original
        original_uid = request.session.uid
        original_session_token = request.session.session_token

        # Crear registro de auditoría
        ip_address = request.httprequest.environ.get('HTTP_X_FORWARDED_FOR', 
                     request.httprequest.environ.get('REMOTE_ADDR', 'Unknown'))
        
        log = env['user.switcher.log'].sudo().create({
            'admin_user_id': original_uid,
            'target_user_id': target_user_id,
            'session_token': original_session_token,
            'ip_address': ip_address,
            'state': 'active',
        })

        # Guardar el uid original y log id en la sesión
        request.session[SESSION_ORIGINAL_ADMIN_KEY] = original_uid
        request.session[SESSION_LOG_ID] = log.id

        # Cambiar la sesión al usuario objetivo
        request.session.uid = target_user_id
        request.session.login = target_user.login
        request.session.session_token = target_user.sudo()._compute_session_token(request.session.sid)

        _logger.info(
            'Admin user %s (id=%d) impersonated user %s (id=%d)',
            env.user.name, original_uid, target_user.name, target_user_id
        )

        return {
            'success': True,
            'target_user': {
                'id': target_user.id,
                'name': target_user.name,
                'login': target_user.login,
            },
            'original_admin_id': original_uid,
            'log_id': log.id,
        }

    @http.route('/web/user_switcher/restore', type='json', auth='user', methods=['POST'])
    def restore_admin_session(self):
        """
        Restaura la sesión original del administrador.
        """
        original_admin_id = request.session.get(SESSION_ORIGINAL_ADMIN_KEY)
        log_id = request.session.get(SESSION_LOG_ID)

        if not original_admin_id:
            return {'error': _('No hay sesión de administrador que restaurar.')}

        env = request.env

        # Verificar que el admin original existe
        original_admin = env['res.users'].sudo().browse(original_admin_id)
        if not original_admin.exists():
            return {'error': _('Administrador original no encontrado.')}

        # Actualizar el registro de auditoría
        if log_id:
            log = env['user.switcher.log'].sudo().browse(log_id)
            if log.exists():
                log.write({
                    'restore_date': fields.Datetime.now(),
                    'state': 'restored',
                })

        # Limpiar datos de sesión de impersonación
        current_user_name = env.user.name
        request.session.pop(SESSION_ORIGINAL_ADMIN_KEY, None)
        request.session.pop(SESSION_LOG_ID, None)

        # Restaurar sesión del administrador
        request.session.uid = original_admin_id
        request.session.login = original_admin.login
        request.session.session_token = original_admin.sudo()._compute_session_token(request.session.sid)

        _logger.info(
            'Admin user %s (id=%d) restored session from impersonating user %s',
            original_admin.name, original_admin_id, current_user_name
        )

        return {
            'success': True,
            'admin': {
                'id': original_admin.id,
                'name': original_admin.name,
            }
        }

    @http.route('/web/user_switcher/status', type='json', auth='user', methods=['POST'])
    def get_switch_status(self):
        """
        Devuelve el estado actual de la sesión (si estamos en modo impersonación).
        """
        original_admin_id = request.session.get(SESSION_ORIGINAL_ADMIN_KEY)
        log_id = request.session.get(SESSION_LOG_ID)

        if original_admin_id:
            env = request.env
            original_admin = env['res.users'].sudo().browse(original_admin_id)
            current_user = env.user

            return {
                'is_impersonating': True,
                'original_admin': {
                    'id': original_admin.id,
                    'name': original_admin.name if original_admin.exists() else 'Desconocido',
                },
                'current_user': {
                    'id': current_user.id,
                    'name': current_user.name,
                },
                'log_id': log_id,
            }

        return {
            'is_impersonating': False,
        }


# Importar fields aquí para el uso en restore
from odoo import fields
