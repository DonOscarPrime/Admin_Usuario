# -*- coding: utf-8 -*-
from odoo import models, fields


class UserSwitcherLog(models.Model):
    _name = 'user.switcher.log'
    _description = 'Registro de Auditoría - Impersonación de Usuarios'
    _order = 'switch_date desc'
    _rec_name = 'admin_user_id'

    admin_user_id = fields.Many2one(
        'res.users',
        string='Administrador',
        required=True,
        ondelete='restrict',
    )
    target_user_id = fields.Many2one(
        'res.users',
        string='Usuario Objetivo',
        required=True,
        ondelete='restrict',
    )
    switch_date = fields.Datetime(
        string='Fecha de Acceso',
        default=fields.Datetime.now,
        required=True,
    )
    restore_date = fields.Datetime(
        string='Fecha de Restauración',
    )
    session_token = fields.Char(
        string='Token de Sesión',
        help='Token de sesión original del administrador',
    )
    ip_address = fields.Char(
        string='Dirección IP',
    )
    state = fields.Selection([
        ('active', 'Sesión Activa'),
        ('restored', 'Sesión Restaurada'),
    ], string='Estado', default='active', required=True)

    duration = fields.Char(
        string='Duración',
        compute='_compute_duration',
        store=False,
    )

    def _compute_duration(self):
        for record in self:
            if record.switch_date and record.restore_date:
                delta = record.restore_date - record.switch_date
                total_seconds = int(delta.total_seconds())
                hours, remainder = divmod(total_seconds, 3600)
                minutes, seconds = divmod(remainder, 60)
                record.duration = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
            elif record.switch_date:
                record.duration = 'Activa'
            else:
                record.duration = 'N/A'
