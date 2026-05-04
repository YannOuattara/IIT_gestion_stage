# -*- coding: utf-8 -*-

from odoo import models, fields, api


class IitDemandeStage(models.Model):
    _name = 'iit.demande.stage'
    _description = 'Demande de stage'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'reference'
    _order = 'date_demande desc'

    # ==================== INFORMATIONS ====================
    reference = fields.Char(
        string='Référence',
        readonly=True,
        copy=False,
        default='Nouveau'
    )
    date_demande = fields.Date(
        string='Date de demande',
        default=fields.Date.today,
        tracking=True
    )
    sujet_stage = fields.Char(
        string='Sujet du stage',
        tracking=True
    )
    date_debut_prevue = fields.Date(
        string='Date de début prévue',
        tracking=True
    )
    date_fin_prevue = fields.Date(
        string='Date de fin prévue',
        tracking=True
    )
    statut = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('soumise', 'Soumise'),
        ('validee', 'Validée'),
        ('rejetee', 'Rejetée'),
        ('annulee', 'Annulée'),
    ],
        string='Statut',
        default='brouillon',
        tracking=True
    )
    motif_rejet = fields.Text(
        string='Motif de rejet',
        tracking=True
    )
    observations = fields.Text(
        string='Observations'
    )

    # ==================== RELATIONS ====================
    etudiant_id = fields.Many2one(
        'iit.etudiant',
        string='Etudiant',
        required=True,
        ondelete='cascade',
        tracking=True
    )
    entreprise_id = fields.Many2one(
        'iit.entreprise',
        string='Entreprise d\'accueil',
        required=True,
        tracking=True
    )
    encadreur_academique_id = fields.Many2one(
        'iit.enseignant',
        string='Encadreur académique',
        tracking=True
    )
    validateur_id = fields.Many2one(
        'iit.administrateur',
        string='Validé par',
        tracking=True
    )
    annee_academique_id = fields.Many2one(
        'iit.annee.academique',
        string='Année académique',
        tracking=True
    )

    # ==================== MÉTHODES ====================
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('reference', 'Nouveau') == 'Nouveau':
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'iit.demande.stage'
                ) or 'Nouveau'
        return super().create(vals_list)

    def soumettre(self):
        self.ensure_one()
        self.statut = 'soumise'

    def valider(self):
        self.ensure_one()
        self.statut = 'validee'

    def rejeter(self):
        self.ensure_one()
        self.statut = 'rejetee'

    def annuler(self):
        self.ensure_one()
        self.statut = 'annulee'