# -*- coding: utf-8 -*-

from odoo import models, fields


class IitJury(models.Model):
    _name = 'iit.jury'
    _description = 'Jury de soutenance'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'reference'

    # ==================== INFORMATIONS ====================
    reference = fields.Char(
        string='Référence',
        readonly=True,
        copy=False,
        default='Nouveau'
    )
    date_constitution = fields.Date(
        string='Date de constitution',
        default=fields.Date.today
    )
    observations = fields.Text(
        string='Observations'
    )

    # ==================== RELATIONS ====================
    president_id = fields.Many2one(
        'iit.enseignant',
        string='Président du jury',
        required=True,
        tracking=True
    )
    membre_ids = fields.Many2many(
        'iit.enseignant',
        'iit_jury_enseignant_rel',
        'jury_id',
        'enseignant_id',
        string='Membres du jury'
    )
    soutenance_ids = fields.One2many(
        'iit.soutenance',
        'jury_id',
        string='Soutenances'
    )

    # ==================== STATISTIQUES ====================
    nombre_membres = fields.Integer(
        string='Nombre de membres',
        compute='_compute_statistiques'
    )

    def _compute_statistiques(self):
        for rec in self:
            rec.nombre_membres = len(rec.membre_ids)

    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('reference', 'Nouveau') == 'Nouveau':
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'iit.jury'
                ) or 'Nouveau'
        return super().create(vals_list)