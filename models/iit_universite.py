# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class IitUniversite(models.Model):
    _name = 'iit.universite'
    _description = 'Institut Ivoirien de Technologie'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'nom'

    # ==================== INFORMATIONS GÉNÉRALES ====================
    nom = fields.Char(
        string='Nom de l\'établissement',
        required=True,
        tracking=True,
        default='Institut Ivoirien de Technologie'
    )
    sigle = fields.Char(
        string='Sigle',
        default='IIT'
    )
    adresse = fields.Text(
        string='Adresse',
        default='Zone Franche VITIB'
    )
    ville = fields.Char(
        string='Ville',
        default='Grand-Bassam'
    )
    pays = fields.Char(
        string='Pays',
        default='Côte d\'Ivoire'
    )
    telephone = fields.Char(
        string='Téléphone'
    )
    email_contact = fields.Char(
        string='Email de contact'
    )
    site_web = fields.Char(
        string='Site web',
        default='https://www.iit.ci'
    )
    smtp_serveur = fields.Char(
        string='Serveur SMTP'
    )
    logo = fields.Binary(
        string='Logo'
    )

    # ==================== PARAMÈTRES ====================
    nombre_max_etudiants_par_encadreur = fields.Integer(
        string='Nombre max d\'étudiants par encadreur',
        default=5,
        tracking=True
    )
    duree_min_stage = fields.Integer(
        string='Durée minimale de stage (semaines)',
        default=8
    )
    duree_max_stage = fields.Integer(
        string='Durée maximale de stage (semaines)',
        default=26
    )

    # ==================== RELATIONS ====================
    annee_academique_active_id = fields.Many2one(
        'iit.annee.academique',
        string='Année académique active',
        tracking=True
    )
    filiere_ids = fields.One2many(
        'iit.filiere',
        'universite_id',
        string='Filières'
    )
    departement_ids = fields.One2many(
        'iit.departement',
        'universite_id',
        string='Départements'
    )
    annee_academique_ids = fields.One2many(
        'iit.annee.academique',
        'universite_id',
        string='Années académiques'
    )

    # ==================== STATISTIQUES (calculées) ====================
    nombre_filieres = fields.Integer(
        string='Nombre de filières',
        compute='_compute_statistiques'
    )
    nombre_departements = fields.Integer(
        string='Nombre de départements',
        compute='_compute_statistiques'
    )
    nombre_etudiants = fields.Integer(
        string='Nombre d\'étudiants',
        compute='_compute_statistiques'
    )
    nombre_stages_en_cours = fields.Integer(
        string='Stages en cours',
        compute='_compute_statistiques'
    )

    # ==================== CONTRAINTES ====================
    _sql_constraints = [
        (
            'unique_nom',
            'UNIQUE(nom)',
            'Un établissement avec ce nom existe déjà !'
        )
    ]

    # ==================== MÉTHODES CALCULÉES ====================
    @api.depends('filiere_ids', 'departement_ids')
    def _compute_statistiques(self):
        for rec in self:
            rec.nombre_filieres = len(rec.filiere_ids)
            rec.nombre_departements = len(rec.departement_ids)
            rec.nombre_etudiants = self.env['iit.etudiant'].search_count(
                []
            ) if 'iit.etudiant' in self.env else 0
            rec.nombre_stages_en_cours = self.env['iit.stage'].search_count([
                ('statut', '=', 'en_cours')
            ]) if 'iit.stage' in self.env else 0

    # ==================== MÉTHODES ====================
    @api.constrains('nombre_max_etudiants_par_encadreur')
    def _check_nombre_max_etudiants(self):
        for rec in self:
            if rec.nombre_max_etudiants_par_encadreur <= 0:
                raise ValidationError(
                    'Le nombre maximum d\'étudiants par encadreur '
                    'doit être supérieur à zéro !'
                )

    def configurer_parametres_iit(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Paramètres IIT',
            'res_model': 'iit.universite',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'current',
        }

    @api.model
    def get_iit(self):
        """Retourne l'instance unique de l'IIT"""
        iit = self.search([], limit=1)
        if not iit:
            iit = self.create({
                'nom': 'Institut Ivoirien de Technologie',
                'sigle': 'IIT',
                'ville': 'Grand-Bassam',
                'pays': 'Côte d\'Ivoire',
            })
        return iit