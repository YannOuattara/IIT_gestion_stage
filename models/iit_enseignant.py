# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class IitEnseignant(models.Model):
    _name = 'iit.enseignant'
    _description = 'Enseignant Encadreur IIT'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'
    _order = 'name asc'

    # ==================== INFORMATIONS PERSONNELLES ====================
    name = fields.Char(
        string='Nom complet',
        compute='_compute_name',
        store=True
    )
    nom = fields.Char(
        string='Nom',
        required=True,
        tracking=True
    )
    prenom = fields.Char(
        string='Prénom',
        required=True,
        tracking=True
    )
    matricule = fields.Char(
        string='Matricule enseignant',
        required=True,
        tracking=True,
        copy=False
    )
    email = fields.Char(
        string='Email',
        related='user_id.email',
        readonly=True
    )
    telephone = fields.Char(
        string='Téléphone',
        tracking=True
    )
    specialite = fields.Char(
        string='Spécialité',
        required=True,
        tracking=True
    )

    # ==================== INFORMATIONS ACADÉMIQUES ====================
    departement_id = fields.Many2one(
        'iit.departement',
        string='Département',
        tracking=True
    )

    # ==================== COMPTE UTILISATEUR ====================
    user_id = fields.Many2one(
        'res.users',
        string='Compte utilisateur',
        ondelete='cascade',
        copy=False
    )
    actif = fields.Boolean(
        string='Actif',
        default=True,
        tracking=True
    )

    # ==================== PARAMÈTRES D'ENCADREMENT ====================
    nombre_max_etudiants = fields.Integer(
        string='Nombre max d\'étudiants',
        default=5,
        tracking=True
    )
    nombre_etudiants_encadres = fields.Integer(
        string='Etudiants encadrés actuellement',
        default=0,
        tracking=True
    )
    quota_disponible = fields.Boolean(
        string='Quota disponible',
        compute='_compute_quota'
    )

    # ==================== CONTRAINTES ====================
    _sql_constraints = [
        (
            'unique_matricule',
            'UNIQUE(matricule)',
            'Un enseignant avec ce matricule existe déjà !'
        )
    ]

    # ==================== MÉTHODES CALCULÉES ====================
    @api.depends('nom', 'prenom')
    def _compute_name(self):
        for rec in self:
            rec.name = f"{rec.nom or ''} {rec.prenom or ''}".strip()

    @api.depends('nombre_etudiants_encadres', 'nombre_max_etudiants')
    def _compute_quota(self):
        for rec in self:
            rec.quota_disponible = (
                rec.nombre_etudiants_encadres < rec.nombre_max_etudiants
            )

    # ==================== MÉTHODES ====================
    @api.constrains('nombre_max_etudiants')
    def _check_nombre_max(self):
        for rec in self:
            if rec.nombre_max_etudiants <= 0:
                raise ValidationError(
                    'Le nombre maximum d\'étudiants doit être '
                    'supérieur à zéro !'
                )