# -*- coding: utf-8 -*-

from odoo import models, fields, api


class IitEntreprise(models.Model):
    _name = 'iit.entreprise'
    _description = 'Entreprise partenaire IIT'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'nom'
    _order = 'nom asc'

    # ==================== INFORMATIONS GÉNÉRALES ====================
    nom = fields.Char(
        string='Nom de l\'entreprise',
        required=True,
        tracking=True
    )
    secteur_activite = fields.Char(
        string='Secteur d\'activité',
        tracking=True
    )
    adresse = fields.Text(
        string='Adresse'
    )
    ville = fields.Char(
        string='Ville',
        default='Abidjan'
    )
    pays = fields.Char(
        string='Pays',
        default='Côte d\'Ivoire'
    )
    telephone = fields.Char(
        string='Téléphone'
    )
    email = fields.Char(
        string='Email'
    )
    site_web = fields.Char(
        string='Site web'
    )
    nom_contact = fields.Char(
        string='Nom du contact principal',
        tracking=True
    )
    logo = fields.Binary(
        string='Logo'
    )
    actif = fields.Boolean(
        string='Actif',
        default=True,
        tracking=True
    )

    # ==================== COMPTE UTILISATEUR ====================
    user_id = fields.Many2one(
        'res.users',
        string='Compte utilisateur',
        ondelete='set null',
        copy=False
    )

    # ==================== STATISTIQUES ====================
    nombre_offres = fields.Integer(
        string='Offres publiées',
        compute='_compute_statistiques'
    )
    nombre_stagiaires = fields.Integer(
        string='Stagiaires accueillis',
        compute='_compute_statistiques'
    )
    nombre_encadreurs = fields.Integer(
        string='Nombre d\'encadreurs',
        compute='_compute_statistiques'
    )

    # ==================== RELATIONS ====================
    encadreur_ids = fields.One2many(
        'iit.encadreur.entreprise',
        'entreprise_id',
        string='Encadreurs entreprise'
    )

    # ==================== CONTRAINTES ====================
    _sql_constraints = [
        (
            'unique_nom',
            'UNIQUE(nom)',
            'Une entreprise avec ce nom existe déjà !'
        )
    ]

    # ==================== MÉTHODES CALCULÉES ====================
    @api.depends('encadreur_ids')
    def _compute_statistiques(self):
        for rec in self:
            rec.nombre_encadreurs = len(rec.encadreur_ids)
            rec.nombre_offres = self.env['iit.offre.stage'].search_count([
                ('entreprise_id', '=', rec.id)
            ]) if 'iit.offre.stage' in self.env else 0
            rec.nombre_stagiaires = self.env['iit.stage'].search_count([
                ('entreprise_id', '=', rec.id)
            ]) if 'iit.stage' in self.env else 0