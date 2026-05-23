# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class IitStage(models.Model):
    _name = 'iit.stage'
    _description = 'Stage universitaire IIT'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'reference'
    _order = 'date_debut desc'

    # ==================== INFORMATIONS ====================
    reference = fields.Char(
        string='Référence',
        readonly=True,
        copy=False,
        default='Nouveau'
    )
    sujet = fields.Char(
        string='Sujet du stage',
        required=True,
        tracking=True
    )
    date_debut = fields.Date(
        string='Date de début',
        required=True,
        tracking=True
    )
    date_fin = fields.Date(
        string='Date de fin',
        required=True,
        tracking=True
    )
    statut = fields.Selection([
        ('planifie', 'Planifié'),
        ('en_cours', 'En cours'),
        ('termine', 'Terminé'),
        ('valide', 'Validé'),
        ('abandonne', 'Abandonné'),
    ],
        string='Statut',
        default='planifie',
        tracking=True
    )
    note_finale = fields.Float(
        string='Note finale',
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
    encadreur_entreprise_id = fields.Many2one(
        'iit.encadreur.entreprise',
        string='Encadreur entreprise',
        tracking=True
    )
    annee_academique_id = fields.Many2one(
        'iit.annee.academique',
        string='Année académique',
        tracking=True
    )
    filiere_id = fields.Many2one(
        'iit.filiere',
        string='Filière',
        related='etudiant_id.filiere_id',
        store=True,
        readonly=True
    )
    convention_ids = fields.One2many(
        'iit.convention',
        'stage_id',
        string='Conventions'
    )
    rapport_ids = fields.One2many(
        'iit.rapport.stage',
        'stage_id',
        string='Rapports'
    )
    evaluation_ids = fields.One2many(
        'iit.evaluation',
        'stage_id',
        string='Evaluations'
    )
    soutenance_id = fields.Many2one(
        'iit.soutenance',
        string='Soutenance',
        tracking=True
    )

    # ==================== STATISTIQUES ====================
    duree_jours = fields.Integer(
        string='Durée (jours)',
        compute='_compute_duree'
    )
    nombre_rapports = fields.Integer(
        string='Nombre de rapports',
        compute='_compute_statistiques'
    )
    rapport_a_valider = fields.Boolean(
        string='Rapport à valider',
        compute='_compute_rapport_flags',
        store=False,
    )
    rapport_valide = fields.Boolean(
        string='Rapport validé',
        compute='_compute_rapport_flags',
        store=False,
    )

    # ==================== CONTRAINTES ====================
    @api.constrains('date_debut', 'date_fin')
    def _check_dates(self):
        for rec in self:
            if rec.date_debut and rec.date_fin:
                if rec.date_debut >= rec.date_fin:
                    raise ValidationError(
                        'La date de fin doit être postérieure '
                        'à la date de début !'
                    )

    @api.constrains('encadreur_entreprise_id')
    def _check_encadreur_entreprise_unique(self):
        for rec in self:
            if not rec.encadreur_entreprise_id:
                continue
            domaine = [
                ('encadreur_entreprise_id', '=', rec.encadreur_entreprise_id.id),
                ('statut', 'not in', ['termine', 'valide', 'abandonne']),
                ('id', '!=', rec.id),
            ]
            if self.search_count(domaine):
                raise ValidationError(
                    f"L'encadreur entreprise '{rec.encadreur_entreprise_id.name}' "
                    "est déjà assigné à un autre étudiant. "
                    "Un encadreur entreprise ne peut superviser qu'un seul étudiant à la fois."
                )

    @api.constrains('note_finale')
    def _check_note(self):
        for rec in self:
            if rec.note_finale and (
                rec.note_finale < 0 or rec.note_finale > 20
            ):
                raise ValidationError(
                    'La note finale doit être comprise entre 0 et 20 !'
                )

    # ==================== MÉTHODES CALCULÉES ====================
    @api.depends('date_debut', 'date_fin')
    def _compute_duree(self):
        for rec in self:
            if rec.date_debut and rec.date_fin:
                delta = rec.date_fin - rec.date_debut
                rec.duree_jours = delta.days
            else:
                rec.duree_jours = 0

    @api.depends('rapport_ids')
    def _compute_statistiques(self):
        for rec in self:
            rec.nombre_rapports = len(rec.rapport_ids)

    @api.depends('rapport_ids.statut')
    def _compute_rapport_flags(self):
        for rec in self:
            statuts = rec.rapport_ids.mapped('statut')
            rec.rapport_a_valider = any(s in ('depose', 'en_cours_correction') for s in statuts)
            rec.rapport_valide = any(s == 'valide' for s in statuts)

    # ==================== MÉTHODES ====================
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('reference', 'Nouveau') == 'Nouveau':
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'iit.stage'
                ) or 'Nouveau'
        return super().create(vals_list)

    def demarrer(self):
        self.ensure_one()
        self.statut = 'en_cours'

    def terminer(self):
        self.ensure_one()
        self.statut = 'termine'

    def valider(self):
        self.ensure_one()
        self.statut = 'valide'

    def abandonner(self):
        self.ensure_one()
        self.statut = 'abandonne'