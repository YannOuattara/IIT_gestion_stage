# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class IitSoutenance(models.Model):
    _name = 'iit.soutenance'
    _description = 'Soutenance de stage'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'reference'
    _order = 'date_soutenance desc'

    # ==================== INFORMATIONS ====================
    reference = fields.Char(
        string='Référence',
        readonly=True,
        copy=False,
        default='Nouveau'
    )
    date_soutenance = fields.Datetime(
        string='Date et heure de soutenance',
        required=True,
        tracking=True
    )
    salle = fields.Char(
        string='Salle',
        tracking=True
    )
    duree_minutes = fields.Integer(
        string='Durée (minutes)',
        default=30,
        tracking=True
    )
    statut = fields.Selection([
        ('planifiee', 'Planifiée'),
        ('en_cours', 'En cours'),
        ('terminee', 'Terminée'),
        ('annulee', 'Annulée'),
        ('reportee', 'Reportée'),
    ],
        string='Statut',
        default='planifiee',
        tracking=True
    )
    note_soutenance = fields.Float(
        string='Note de soutenance /20',
        tracking=True
    )
    observations = fields.Text(
        string='Observations'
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
    jury_id = fields.Many2one(
        'iit.jury',
        string='Jury',
        tracking=True
    )

    # ==================== CONTRAINTES ====================
    @api.constrains('note_soutenance')
    def _check_note(self):
        for rec in self:
            if rec.note_soutenance and (
                rec.note_soutenance < 0 or rec.note_soutenance > 20
            ):
                raise ValidationError(
                    'La note doit être comprise entre 0 et 20 !'
                )

    # ==================== MÉTHODES ====================
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('reference', 'Nouveau') == 'Nouveau':
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'iit.soutenance'
                ) or 'Nouveau'
        return super().create(vals_list)

    def demarrer(self):
        self.ensure_one()
        self.statut = 'en_cours'

    def terminer(self):
        self.ensure_one()
        self.statut = 'terminee'

    def annuler(self):
        self.ensure_one()
        self.statut = 'annulee'

    def reporter(self):
        self.ensure_one()
        self.statut = 'reportee'