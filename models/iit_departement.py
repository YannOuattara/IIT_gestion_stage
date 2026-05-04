# -*- coding: utf-8 -*-

from odoo import models, fields, api


class IitDepartement(models.Model):
    _name = 'iit.departement'
    _description = 'Département IIT'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'nom'
    _order = 'nom asc'

    # ==================== INFORMATIONS ====================
    nom = fields.Char(
        string='Nom du département',
        required=True,
        tracking=True
    )
    code = fields.Char(
        string='Code',
        required=True,
        tracking=True
    )
    description = fields.Text(
        string='Description'
    )
    actif = fields.Boolean(
        string='Actif',
        default=True
    )

    # ==================== RELATIONS ====================
    universite_id = fields.Many2one(
        'iit.universite',
        string='Université',
        required=True,
        ondelete='cascade'
    )
    chef_id = fields.Many2one(
        'iit.enseignant',
        string='Chef de département',
        ondelete='set null'
    )
    filiere_ids = fields.One2many(
        'iit.filiere',
        'departement_id',
        string='Filières'
    )

    # ==================== STATISTIQUES ====================
    nombre_filieres = fields.Integer(
        string='Nombre de filières',
        compute='_compute_statistiques'
    )
    nombre_enseignants = fields.Integer(
        string='Nombre d\'enseignants',
        compute='_compute_statistiques'
    )

    # ==================== CONTRAINTES ====================
    _sql_constraints = [
        (
            'unique_code',
            'UNIQUE(code)',
            'Un département avec ce code existe déjà !'
        )
    ]

    # ==================== MÉTHODES ====================
    @api.depends('filiere_ids')
    def _compute_statistiques(self):
        for rec in self:
            rec.nombre_filieres = len(rec.filiere_ids)
            rec.nombre_enseignants = self.env['iit.enseignant'].search_count([
                ('departement_id', '=', rec.id)
            ]) if 'iit.enseignant' in self.env else 0