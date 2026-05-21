# -*- coding: utf-8 -*-

from odoo import models, fields


class IitNotification(models.Model):
    _name = 'iit.notification'
    _description = 'Notification IIT'
    _rec_name = 'titre'
    _order = 'date_creation desc'

    # ==================== INFORMATIONS ====================
    titre = fields.Char(
        string='Titre',
        required=True
    )
    message = fields.Text(
        string='Message',
        required=True
    )
    type_notification = fields.Selection([
        ('info', 'Information'),
        ('succes', 'Succès'),
        ('avertissement', 'Avertissement'),
        ('erreur', 'Erreur'),
    ],
        string='Type',
        default='info'
    )
    date_creation = fields.Datetime(
        string='Date de création',
        default=fields.Datetime.now
    )
    est_lue = fields.Boolean(
        string='Lue',
        default=False
    )
    date_lecture = fields.Datetime(
        string='Date de lecture'
    )

    # ==================== RELATIONS ====================
    destinataire_id = fields.Many2one(
        'res.users',
        string='Destinataire',
        required=True,
        ondelete='cascade'
    )
    expediteur_id = fields.Many2one(
        'res.users',
        string='Expéditeur'
    )

    # ==================== MÉTHODES ====================
    def marquer_lue(self):
        self.ensure_one()
        self.write({
            'est_lue': True,
            'date_lecture': fields.Datetime.now(),
        })