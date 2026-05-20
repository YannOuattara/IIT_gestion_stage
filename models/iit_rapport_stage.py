# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class IitRapportStage(models.Model):
    _name = 'iit.rapport.stage'
    _description = 'Rapport de stage'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'titre'
    _order = 'date_depot desc'

    # ==================== INFORMATIONS ====================
    titre = fields.Char(
        string='Titre du rapport',
        required=True,
        tracking=True
    )
    type_rapport = fields.Selection([
        ('intermediaire', 'Rapport intermédiaire'),
        ('final', 'Rapport final'),
    ],
        string='Type de rapport',
        required=True,
        tracking=True
    )
    date_depot = fields.Date(
        string='Date de dépôt',
        default=fields.Date.today,
        tracking=True
    )
    resume = fields.Text(
        string='Résumé'
    )
    statut = fields.Selection([
        ('depose', 'Déposé'),
        ('en_cours_correction', 'En cours de correction'),
        ('valide', 'Validé'),
        ('rejete', 'Rejeté'),
    ],
        string='Statut',
        default='depose',
        tracking=True
    )
    motif_rejet = fields.Text(
        string='Motif de rejet',
        tracking=True
    )
    commentaires_encadreur = fields.Text(
        string='Commentaires de l\'encadreur',
        tracking=True
    )
    note = fields.Float(
        string='Note',
        tracking=True
    )
    fichier_rapport = fields.Binary(
        string='Fichier rapport',
        attachment=True
    )
    fichier_nom = fields.Char(
        string='Nom du fichier'
    )

    # ==================== RELATIONS ====================
    stage_id = fields.Many2one(
        'iit.stage',
        string='Stage',
        required=True,
        ondelete='cascade',
        tracking=True
    )
    etudiant_id = fields.Many2one(
        'iit.etudiant',
        string='Etudiant',
        related='stage_id.etudiant_id',
        store=True,
        readonly=True
    )
    encadreur_id = fields.Many2one(
        'iit.enseignant',
        string='Encadreur académique',
        related='stage_id.encadreur_academique_id',
        store=True,
        readonly=True
    )

    # ==================== CONTRAINTES ====================
    @api.constrains('note')
    def _check_note(self):
        for rec in self:
            if rec.note and (rec.note < 0 or rec.note > 20):
                raise ValidationError(
                    'La note doit être comprise entre 0 et 20 !'
                )

    # ==================== MÉTHODES ====================
    def valider(self):
        self.ensure_one()
        self.statut = 'valide'

    def rejeter(self):
        self.ensure_one()
        self.statut = 'rejete'