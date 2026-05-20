# -*- coding: utf-8 -*-

from odoo import models, fields, api


class IitConvention(models.Model):
    _name = 'iit.convention'
    _description = 'Convention de stage'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'reference'
    _order = 'date_creation desc'

    # ==================== INFORMATIONS ====================
    reference = fields.Char(
        string='Référence',
        readonly=True,
        copy=False,
        default='Nouveau'
    )
    date_creation = fields.Date(
        string='Date de création',
        default=fields.Date.today,
        tracking=True
    )
    date_signature_etudiant = fields.Date(
        string='Date signature étudiant',
        tracking=True
    )
    date_signature_entreprise = fields.Date(
        string='Date signature entreprise',
        tracking=True
    )
    date_signature_iit = fields.Date(
        string='Date signature IIT',
        tracking=True
    )
    statut = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('en_attente_signatures', 'En attente de signatures'),
        ('signee', 'Signée'),
        ('annulee', 'Annulée'),
    ],
        string='Statut',
        default='brouillon',
        tracking=True
    )
    observations = fields.Text(
        string='Observations'
    )
    fichier_convention = fields.Binary(
        string='Fichier convention',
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
    entreprise_id = fields.Many2one(
        'iit.entreprise',
        string='Entreprise',
        related='stage_id.entreprise_id',
        store=True,
        readonly=True
    )

    # ==================== MÉTHODES ====================
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('reference', 'Nouveau') == 'Nouveau':
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'iit.convention'
                ) or 'Nouveau'
        return super().create(vals_list)

    def envoyer_pour_signature(self):
        self.ensure_one()
        self.statut = 'en_attente_signatures'

    def marquer_signee(self):
        self.ensure_one()
        self.write({
            'statut': 'signee',
            'date_signature_iit': fields.Date.today(),
        })