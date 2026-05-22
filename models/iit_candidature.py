# -*- coding: utf-8 -*-

from datetime import timedelta

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class IitCandidature(models.Model):
    _name = 'iit.candidature'
    _description = 'Candidature à une offre de stage'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'reference'
    _order = 'date_candidature desc'

    # ==================== INFORMATIONS ====================
    reference = fields.Char(
        string='Référence',
        readonly=True,
        copy=False,
        default='Nouveau'
    )
    date_candidature = fields.Date(
        string='Date de candidature',
        default=fields.Date.today,
        tracking=True
    )
    lettre_motivation = fields.Text(
        string='Lettre de motivation',
        tracking=True
    )
    lettre_motivation_fichier = fields.Binary(
        string='Lettre de motivation (fichier)',
        attachment=True
    )
    lettre_motivation_nom = fields.Char(
        string='Nom de la lettre de motivation'
    )
    cv = fields.Binary(
        string='CV',
        attachment=True
    )
    cv_nom = fields.Char(
        string='Nom du CV'
    )
    statut = fields.Selection([
        ('soumise', 'Soumise'),
        ('en_cours', 'En cours d\'examen'),
        ('acceptee', 'Acceptée'),
        ('refusee', 'Refusée'),
        ('annulee', 'Annulée'),
    ],
        string='Statut',
        default='soumise',
        tracking=True
    )
    motif_refus = fields.Text(
        string='Motif de refus',
        tracking=True
    )
    date_reponse = fields.Date(
        string='Date de réponse',
        tracking=True
    )

    # ==================== RELATIONS ====================
    etudiant_id = fields.Many2one(
        'iit.etudiant',
        string='Etudiant',
        required=True,
        ondelete='cascade',
        tracking=True
    )
    offre_id = fields.Many2one(
        'iit.offre.stage',
        string='Offre de stage',
        required=True,
        ondelete='cascade',
        tracking=True
    )
    entreprise_id = fields.Many2one(
        'iit.entreprise',
        string='Entreprise',
        related='offre_id.entreprise_id',
        store=True,
        readonly=True
    )

    # ==================== CONTRAINTES ====================
    _sql_constraints = [
        (
            'unique_candidature',
            'UNIQUE(etudiant_id, offre_id)',
            'Vous avez déjà postulé à cette offre de stage !'
        )
    ]

    # ==================== MÉTHODES ====================
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('reference', 'Nouveau') == 'Nouveau':
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'iit.candidature'
                ) or 'Nouveau'
        return super().create(vals_list)

    def accepter(self):
        self.ensure_one()
        self.write({
            'statut': 'acceptee',
            'date_reponse': fields.Date.today(),
        })

        # Créer automatiquement le stage si pas déjà existant
        stage_existant = self.env['iit.stage'].search([
            ('etudiant_id', '=', self.etudiant_id.id),
            ('entreprise_id', '=', self.entreprise_id.id),
            ('sujet', '=', self.offre_id.titre or 'Stage'),
        ], limit=1)
        if not stage_existant:
            duree_semaines = self.offre_id.duree or 8
            date_debut = fields.Date.today()
            date_fin = date_debut + timedelta(weeks=duree_semaines)
            annee = self.env['iit.annee.academique'].search(
                [('est_active', '=', True)], limit=1
            )
            stage = self.env['iit.stage'].create({
                'sujet': self.offre_id.titre or 'Stage',
                'etudiant_id': self.etudiant_id.id,
                'entreprise_id': self.entreprise_id.id,
                'annee_academique_id': annee.id if annee else False,
                'date_debut': date_debut,
                'date_fin': date_fin,
                'statut': 'planifie',
            })
            # Créer le dossier de stage associé
            self.env['iit.dossier.stage'].create({
                'stage_id': stage.id,
                'statut': 'incomplet',
            })

    def refuser(self):
        self.ensure_one()
        self.write({
            'statut': 'refusee',
            'date_reponse': fields.Date.today(),
        })

    def annuler(self):
        self.ensure_one()
        self.statut = 'annulee'