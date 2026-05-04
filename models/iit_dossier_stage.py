# -*- coding: utf-8 -*-

from odoo import models, fields, api


class IitDossierStage(models.Model):
    _name = 'iit.dossier.stage'
    _description = 'Dossier de stage'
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
        default=fields.Date.today
    )
    statut = fields.Selection([
        ('incomplet', 'Incomplet'),
        ('complet', 'Complet'),
        ('valide', 'Validé'),
        ('archive', 'Archivé'),
    ],
        string='Statut',
        default='incomplet',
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
    document_ids = fields.One2many(
        'iit.document',
        'dossier_id',
        string='Documents'
    )

    # ==================== STATISTIQUES ====================
    nombre_documents = fields.Integer(
        string='Nombre de documents',
        compute='_compute_statistiques'
    )

    # ==================== MÉTHODES ====================
    @api.depends('document_ids')
    def _compute_statistiques(self):
        for rec in self:
            rec.nombre_documents = len(rec.document_ids)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('reference', 'Nouveau') == 'Nouveau':
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'iit.dossier.stage'
                ) or 'Nouveau'
        return super().create(vals_list)

    def valider(self):
        self.ensure_one()
        self.statut = 'valide'

    def archiver(self):
        self.ensure_one()
        self.statut = 'archive'