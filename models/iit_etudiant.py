# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class IitEtudiant(models.Model):
    _name = 'iit.etudiant'
    _description = 'Etudiant IIT'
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
        string='Matricule',
        required=True,
        tracking=True,
        copy=False
    )
    telephone = fields.Char(
        string='Téléphone',
        tracking=True
    )

    # ==================== INFORMATIONS ACADÉMIQUES ====================
    niveau = fields.Selection([
        ('l1', 'Licence 1 (L1)'),
        ('l2', 'Licence 2 (L2)'),
        ('l3', 'Licence 3 (L3)'),
        ('m1', 'Master 1 (M1)'),
        ('m2', 'Master 2 (M2)'),
    ],
        string='Niveau',
        required=True,
        tracking=True
    )
    filiere_id = fields.Many2one(
        'iit.filiere',
        string='Filière',
        required=True,
        tracking=True
    )
    annee_academique_id = fields.Many2one(
        'iit.annee.academique',
        string='Année académique',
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

    # ==================== CONTRAINTES ====================
    _sql_constraints = [
        (
            'unique_matricule',
            'UNIQUE(matricule)',
            'Un étudiant avec ce matricule existe déjà !'
        )
    ]

    # ==================== MÉTHODES CALCULÉES ====================
    @api.depends('nom', 'prenom')
    def _compute_name(self):
        for rec in self:
            rec.name = f"{rec.nom or ''} {rec.prenom or ''}".strip()

    # ==================== MÉTHODES ====================
    @api.constrains('matricule')
    def _check_matricule(self):
        for rec in self:
            if rec.matricule and len(rec.matricule) < 3:
                raise ValidationError(
                    'Le matricule doit contenir au moins 3 caractères !'
                )