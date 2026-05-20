# -*- coding: utf-8 -*-

from odoo import models, fields


class ResPartner(models.Model):
    _inherit = 'res.partner'

    # ==================== CHAMPS IIT ====================
    est_entreprise_iit = fields.Boolean(
        string='Entreprise partenaire IIT',
        default=False
    )
    secteur_activite = fields.Char(
        string='Secteur d\'activité'
    )
    entreprise_iit_id = fields.Many2one(
        'iit.entreprise',
        string='Profil entreprise IIT'
    )