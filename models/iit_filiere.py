# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class IitFiliere(models.Model):
    _name = 'iit.filiere'
    _description = 'Filière de formation IIT'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'nom'
    _order = 'nom asc'

    # ==================== INFORMATIONS ====================
    nom = fields.Char(
        string='Nom de la filière',
        required=True,
        tracking=True
    )
    code = fields.Char(
        string='Code',
        required=True,
        tracking=True
    )
    description = fields.Text(
        string='Description'
    )
    duree_stage_requise = fields.Integer(
        string='Durée de stage requise (semaines)',
        required=True,
        default=8,
        tracking=True
    )
    actif = fields.Boolean(
        string='Actif',
        default=True,
        tracking=True
    )

    # ==================== RELATIONS ====================
    universite_id = fields.Many2one(
        'iit.universite',
        string='Université',
        required=True,
        ondelete='cascade'
    )
    departement_id = fields.Many2one(
        'iit.departement',
        string='Département',
        ondelete='set null'
    )

    # ==================== STATISTIQUES ====================
    nombre_etudiants = fields.Integer(
        string='Nombre d\'étudiants',
        compute='_compute_nombre_etudiants'
    )

    # ==================== CONTRAINTES ====================
    _sql_constraints = [
        (
            'unique_code',
            'UNIQUE(code)',
            'Une filière avec ce code existe déjà !'
        )
    ]

    # ==================== MÉTHODES ====================
    @api.depends()
    def _compute_nombre_etudiants(self):
        for rec in self:
            rec.nombre_etudiants = self.env['iit.etudiant'].search_count([
                ('filiere_id', '=', rec.id)
            ]) if 'iit.etudiant' in self.env else 0

    @api.constrains('duree_stage_requise')
    def _check_duree_stage(self):
        for rec in self:
            if rec.duree_stage_requise <= 0:
                raise ValidationError(
                    'La durée de stage requise doit être supérieure à zéro !'
                )

    def get_regles_validation(self):
        self.ensure_one()
        return {
            'duree_min': self.duree_stage_requise,
            'filiere': self.nom,
            'code': self.code,
        }