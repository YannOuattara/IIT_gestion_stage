# -*- coding: utf-8 -*-

from odoo import models, fields


class IitDocument(models.Model):
    _name = 'iit.document'
    _description = 'Document de dossier de stage'
    _rec_name = 'nom'
    _order = 'date_depot desc'

    # ==================== INFORMATIONS ====================
    nom = fields.Char(
        string='Nom du document',
        required=True
    )
    type_document = fields.Selection([
        ('demande_stage', 'Demande de stage'),
        ('convention', 'Convention de stage'),
        ('rapport_intermediaire', 'Rapport intermédiaire'),
        ('rapport_final', 'Rapport final'),
        ('attestation', 'Attestation de stage'),
        ('fiche_evaluation', 'Fiche d\'évaluation'),
        ('autre', 'Autre'),
    ],
        string='Type de document',
        required=True
    )
    date_depot = fields.Date(
        string='Date de dépôt',
        default=fields.Date.today
    )
    statut = fields.Selection([
        ('depose', 'Déposé'),
        ('valide', 'Validé'),
        ('rejete', 'Rejeté'),
    ],
        string='Statut',
        default='depose'
    )
    fichier = fields.Binary(
        string='Fichier',
        attachment=True
    )
    fichier_nom = fields.Char(
        string='Nom du fichier'
    )
    taille = fields.Integer(
        string='Taille (Ko)'
    )
    observations = fields.Text(
        string='Observations'
    )

    # ==================== RELATIONS ====================
    dossier_id = fields.Many2one(
        'iit.dossier.stage',
        string='Dossier de stage',
        required=True,
        ondelete='cascade'
    )
    etudiant_id = fields.Many2one(
        'iit.etudiant',
        string='Etudiant',
        related='dossier_id.etudiant_id',
        store=True,
        readonly=True
    )
    depose_par_id = fields.Many2one(
        'res.users',
        string='Déposé par',
        default=lambda self: self.env.user
    )

    # ==================== MÉTHODES ====================
    def valider(self):
        self.ensure_one()
        self.statut = 'valide'

    def rejeter(self):
        self.ensure_one()
        self.statut = 'rejete'