# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import date


class IitOffreStage(models.Model):
    _name = 'iit.offre.stage'
    _description = 'Offre de stage IIT'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'titre'
    _order = 'date_publication desc'

    # ==================== INFORMATIONS ====================
    titre = fields.Char(
        string='Titre de l\'offre',
        required=True,
        tracking=True
    )
    description = fields.Html(
        string='Description',
        tracking=True
    )
    domaine = fields.Selection([
        ('developpement_web', 'Développement web'),
        ('developpement_mobile', 'Développement mobile'),
        ('reseaux', 'Réseaux et Télécoms'),
        ('base_de_donnees', 'Base de données'),
        ('cybersecurite', 'Cybersécurité'),
        ('intelligence_artificielle', 'Intelligence Artificielle'),
        ('gestion_projet', 'Gestion de projet'),
        ('autre', 'Autre'),
    ],
        string='Domaine',
        required=True,
        tracking=True
    )
    duree = fields.Integer(
        string='Durée (semaines)',
        required=True,
        tracking=True
    )
    nombre_places = fields.Integer(
        string='Nombre de places',
        default=1,
        tracking=True
    )
    date_publication = fields.Date(
        string='Date de publication',
        default=fields.Date.today,
        tracking=True
    )
    date_limite = fields.Date(
        string='Date limite de candidature',
        required=True,
        tracking=True
    )
    statut = fields.Selection([
        ('ouverte', 'Ouverte'),
        ('fermee', 'Fermée'),
        ('expiree', 'Expirée'),
    ],
        string='Statut',
        default='ouverte',
        tracking=True
    )

    niveau = fields.Selection([
        ('L2', 'L2'),
        ('L3', 'L3'),
        ('Master', 'Master'),
    ],
        string='Niveau requis',
        tracking=True
    )
    type_stage = fields.Selection([
        ('Présentiel', 'Présentiel'),
        ('Télétravail', 'Télétravail'),
        ('Hybride', 'Hybride'),
    ],
        string='Type de stage',
        default='Présentiel',
        tracking=True
    )
    lieu = fields.Char(
        string='Lieu du stage',
        tracking=True
    )
    gratification = fields.Selection([
        ('none', 'Non rémunéré'),
        ('sym', 'Symbolique (< 50 000 FCFA)'),
        ('paid', 'Rémunéré (≥ 50 000 FCFA)'),
    ],
        string='Gratification',
        default='sym',
        tracking=True
    )
    profil = fields.Text(
        string='Profil recherché'
    )
    competences = fields.Text(
        string='Compétences requises'
    )

    # ==================== RELATIONS ====================
    entreprise_id = fields.Many2one(
        'iit.entreprise',
        string='Entreprise',
        required=True,
        ondelete='cascade',
        tracking=True
    )

    # ==================== STATISTIQUES ====================
    nombre_candidatures = fields.Integer(
        string='Nombre de candidatures',
        compute='_compute_statistiques'
    )
    est_expiree = fields.Boolean(
        string='Expirée',
        compute='_compute_expiration'
    )

    # ==================== CONTRAINTES ====================
    @api.constrains('duree')
    def _check_duree(self):
        for rec in self:
            if rec.duree <= 0:
                raise ValidationError(
                    'La durée doit être supérieure à zéro !'
                )

    @api.constrains('nombre_places')
    def _check_places(self):
        for rec in self:
            if rec.nombre_places <= 0:
                raise ValidationError(
                    'Le nombre de places doit être supérieur à zéro !'
                )

    @api.constrains('date_limite', 'date_publication')
    def _check_dates(self):
        for rec in self:
            if rec.date_limite and rec.date_publication:
                if rec.date_limite <= rec.date_publication:
                    raise ValidationError(
                        'La date limite doit être postérieure '
                        'à la date de publication !'
                    )

    # ==================== MÉTHODES CALCULÉES ====================
    @api.depends()
    def _compute_statistiques(self):
        for rec in self:
            rec.nombre_candidatures = self.env[
                'iit.candidature'
            ].search_count([
                ('offre_id', '=', rec.id)
            ]) if 'iit.candidature' in self.env else 0

    @api.depends('date_limite')
    def _compute_expiration(self):
        today = date.today()
        for rec in self:
            rec.est_expiree = (
                rec.date_limite and rec.date_limite < today
            )

    # ==================== MÉTHODES ====================
    def publier(self):
        self.ensure_one()
        self.statut = 'ouverte'

    def fermer(self):
        self.ensure_one()
        self.statut = 'fermee'

    def get_candidatures(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': f'Candidatures - {self.titre}',
            'res_model': 'iit.candidature',
            'view_mode': 'list,form',
            'domain': [('offre_id', '=', self.id)],
            'context': {'default_offre_id': self.id},
        }