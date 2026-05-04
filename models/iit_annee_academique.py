# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class IitAnneeAcademique(models.Model):
    _name = 'iit.annee.academique'
    _description = 'Année académique IIT'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'libelle'
    _order = 'date_debut desc'

    # ==================== INFORMATIONS ====================
    libelle = fields.Char(
        string='Libellé',
        required=True,
        tracking=True
    )
    date_debut = fields.Date(
        string='Date de début',
        required=True,
        tracking=True
    )
    date_fin = fields.Date(
        string='Date de fin',
        required=True,
        tracking=True
    )
    est_active = fields.Boolean(
        string='Année active',
        default=False,
        tracking=True
    )
    description = fields.Text(
        string='Description'
    )

    # ==================== RELATIONS ====================
    universite_id = fields.Many2one(
        'iit.universite',
        string='Université',
        required=True,
        ondelete='cascade'
    )

    # ==================== STATISTIQUES ====================
    nombre_stages = fields.Integer(
        string='Nombre de stages',
        compute='_compute_statistiques'
    )

    # ==================== CONTRAINTES ====================
    _sql_constraints = [
        (
            'unique_libelle',
            'UNIQUE(libelle)',
            'Une année académique avec ce libellé existe déjà !'
        )
    ]

    # ==================== MÉTHODES ====================
    @api.depends()
    def _compute_statistiques(self):
        for rec in self:
            rec.nombre_stages = self.env['iit.stage'].search_count([
                ('annee_academique_id', '=', rec.id)
            ]) if 'iit.stage' in self.env else 0

    @api.constrains('date_debut', 'date_fin')
    def _check_dates(self):
        for rec in self:
            if rec.date_debut and rec.date_fin:
                if rec.date_debut >= rec.date_fin:
                    raise ValidationError(
                        'La date de fin doit être postérieure à la date de début !'
                    )

    def activer(self):
        self.ensure_one()
        self.search([('est_active', '=', True)]).write({'est_active': False})
        self.est_active = True

    def archiver(self):
        self.ensure_one()
        self.est_active = False