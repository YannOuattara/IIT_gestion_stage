# -*- coding: utf-8 -*-

from odoo import models, fields, api


class IitConversation(models.Model):
    _name = 'iit.conversation'
    _description = 'Conversation IIT'
    _order = 'date_derniere_activite desc'

    sujet = fields.Char(string='Sujet', required=True)
    date_creation = fields.Datetime(
        string='Créée le', default=fields.Datetime.now, readonly=True
    )
    date_derniere_activite = fields.Datetime(
        string='Dernière activité',
        compute='_compute_derniere_activite',
        store=True
    )
    initiateur_id = fields.Many2one(
        'res.users', string='Initié par', readonly=True,
        default=lambda self: self.env.user
    )
    participants_ids = fields.Many2many(
        'res.users',
        'iit_conv_participants_rel',
        'conversation_id', 'user_id',
        string='Participants'
    )
    message_ids = fields.One2many(
        'iit.message.interne', 'conversation_id', string='Messages'
    )
    nb_messages = fields.Integer(
        string='Nombre de messages', compute='_compute_nb_messages', store=True
    )
    statut = fields.Selection(
        [('ouvert', 'Ouvert'), ('ferme', 'Fermé')],
        string='Statut', default='ouvert'
    )
    reponse_draft = fields.Text(string='Répondre')

    @api.depends('message_ids.date_envoi')
    def _compute_derniere_activite(self):
        for rec in self:
            dates = rec.message_ids.mapped('date_envoi')
            rec.date_derniere_activite = max(dates) if dates else rec.date_creation

    @api.depends('message_ids')
    def _compute_nb_messages(self):
        for rec in self:
            rec.nb_messages = len(rec.message_ids)

    def action_repondre(self):
        self.ensure_one()
        if not self.reponse_draft or not self.reponse_draft.strip():
            return
        self.env['iit.message.interne'].create({
            'conversation_id': self.id,
            'contenu': self.reponse_draft.strip(),
            'expediteur_id': self.env.user.id,
            'lu_par_ids': [(4, self.env.user.id)],
        })
        self.write({'reponse_draft': False})

    def action_fermer(self):
        self.ensure_one()
        self.statut = 'ferme'

    def action_rouvrir(self):
        self.ensure_one()
        self.statut = 'ouvert'


class IitMessageInterne(models.Model):
    _name = 'iit.message.interne'
    _description = 'Message interne IIT'
    _order = 'date_envoi asc'

    conversation_id = fields.Many2one(
        'iit.conversation', string='Conversation',
        required=True, ondelete='cascade'
    )
    contenu = fields.Text(string='Contenu', required=True)
    date_envoi = fields.Datetime(
        string="Date d'envoi", default=fields.Datetime.now, readonly=True
    )
    expediteur_id = fields.Many2one(
        'res.users', string='Expéditeur', required=True, readonly=True
    )
    lu_par_ids = fields.Many2many(
        'res.users',
        'iit_msg_lu_par_rel',
        'message_id', 'user_id',
        string='Lu par'
    )
