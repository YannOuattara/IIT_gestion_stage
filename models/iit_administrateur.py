# -*- coding: utf-8 -*-

from odoo import models, fields, api


class IitAdministrateur(models.Model):
    _name = 'iit.administrateur'
    _description = 'Administrateur IIT'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'

    # ==================== INFORMATIONS ====================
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
    email = fields.Char(
        string='Email',
        related='user_id.email',
        readonly=True
    )
    telephone = fields.Char(
        string='Téléphone'
    )
    niveau_acces = fields.Selection([
        ('1', 'Accès standard'),
        ('2', 'Accès étendu'),
        ('3', 'Accès total'),
    ],
        string='Niveau d\'accès',
        default='1',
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

    # ==================== MÉTHODES CALCULÉES ====================
    @api.depends('nom', 'prenom')
    def _compute_name(self):
        for rec in self:
            rec.name = f"{rec.nom or ''} {rec.prenom or ''}".strip()