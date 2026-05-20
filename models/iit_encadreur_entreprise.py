# -*- coding: utf-8 -*-

from odoo import models, fields, api


class IitEncadreurEntreprise(models.Model):
    _name = 'iit.encadreur.entreprise'
    _description = 'Encadreur Entreprise IIT'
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
    poste = fields.Char(
        string='Poste',
        required=True,
        tracking=True
    )
    numero_employe = fields.Char(
        string='Numéro employé',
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

    # ==================== RELATIONS ====================
    entreprise_id = fields.Many2one(
        'iit.entreprise',
        string='Entreprise',
        required=True,
        ondelete='cascade',
        tracking=True
    )
    user_id = fields.Many2one(
        'res.users',
        string='Compte utilisateur',
        ondelete='set null',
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