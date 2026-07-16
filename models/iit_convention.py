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

    # ==================== SIGNATURES ÉLECTRONIQUES ====================
    signature_etudiant = fields.Binary(
        string='Signature étudiant',
        attachment=True
    )
    date_signature_etudiant_electronique = fields.Datetime(
        string='Date signature étudiant',
        readonly=True
    )
    signature_entreprise = fields.Binary(
        string='Signature entreprise',
        attachment=True
    )
    date_signature_entreprise_electronique = fields.Datetime(
        string='Date signature entreprise',
        readonly=True
    )
    signature_iit = fields.Binary(
        string='Signature IIT (Directeur des Études)',
        attachment=True
    )
    date_signature_iit_electronique = fields.Datetime(
        string='Date signature IIT',
        readonly=True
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

    def signer_etudiant(self, signature_data):
        """Enregistre la signature électronique de l'étudiant."""
        self.ensure_one()
        self.write({
            'signature_etudiant': signature_data,
            'date_signature_etudiant_electronique': fields.Datetime.now(),
            'date_signature_etudiant': fields.Date.today(),
        })
        self._verifier_signatures_completes()

    def signer_entreprise(self, signature_data):
        """Enregistre la signature électronique de l'entreprise."""
        self.ensure_one()
        self.write({
            'signature_entreprise': signature_data,
            'date_signature_entreprise_electronique': fields.Datetime.now(),
            'date_signature_entreprise': fields.Date.today(),
        })
        self._verifier_signatures_completes()

    def signer_iit(self, signature_data=None):
        """Enregistre la signature électronique de l'IIT (back-office ou portail admin).
        Appelable depuis un bouton back-office (sans arg) ou depuis le portail (avec signature_data).
        """
        self.ensure_one()
        vals = {
            'date_signature_iit_electronique': fields.Datetime.now(),
            'date_signature_iit': fields.Date.today(),
        }
        if signature_data is not None:
            vals['signature_iit'] = signature_data
        self.write(vals)
        self._verifier_signatures_completes()

    def _verifier_signatures_completes(self):
        """Passe automatiquement la convention à 'signee' quand les 3 parties ont signé."""
        self.ensure_one()
        if self.signature_etudiant and self.signature_entreprise and self.signature_iit:
            if self.statut != 'signee':
                self.statut = 'signee'