# -*- coding: utf-8 -*-

from odoo import models, fields


class IitJournalAudit(models.Model):
    _name = 'iit.journal.audit'
    _description = 'Journal d\'audit IIT'
    _rec_name = 'action'
    _order = 'date_action desc'

    # ==================== INFORMATIONS ====================
    action = fields.Char(
        string='Action',
        required=True
    )
    description = fields.Text(
        string='Description'
    )
    date_action = fields.Datetime(
        string='Date de l\'action',
        default=fields.Datetime.now,
        required=True
    )
    modele = fields.Char(
        string='Modèle concerné'
    )
    enregistrement_id = fields.Integer(
        string='ID de l\'enregistrement'
    )
    adresse_ip = fields.Char(
        string='Adresse IP'
    )
    type_action = fields.Selection([
        ('creation', 'Création'),
        ('modification', 'Modification'),
        ('suppression', 'Suppression'),
        ('validation', 'Validation'),
        ('rejet', 'Rejet'),
        ('connexion', 'Connexion'),
        ('deconnexion', 'Déconnexion'),
    ],
        string='Type d\'action',
        required=True
    )

    # ==================== RELATIONS ====================
    utilisateur_id = fields.Many2one(
        'res.users',
        string='Utilisateur',
        required=True,
        ondelete='restrict'
)