# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import AccessError


class ResUsers(models.Model):
    _inherit = 'res.users'

    switcher_log_ids = fields.One2many(
        'user.switcher.log',
        'target_user_id',
        string='Historial de Accesos',
    )
    switcher_log_count = fields.Integer(
        string='Nº Impersonaciones',
        compute='_compute_switcher_log_count',
    )

    def _compute_switcher_log_count(self):
        for user in self:
            user.switcher_log_count = self.env['user.switcher.log'].search_count([
                ('target_user_id', '=', user.id)
            ])

    def action_view_switcher_logs(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Historial de Accesos - %s') % self.name,
            'res_model': 'user.switcher.log',
            'view_mode': 'tree,form',
            'domain': [('target_user_id', '=', self.id)],
            'context': {'default_target_user_id': self.id},
        }
