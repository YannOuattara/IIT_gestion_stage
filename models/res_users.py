# -*- coding: utf-8 -*-

from odoo import models, fields, api


class ResUsers(models.Model):
    _inherit = 'res.users'

    # ==================== RÔLE IIT ====================
    role_iit = fields.Selection([
        ('etudiant', 'Etudiant'),
        ('enseignant', 'Enseignant Encadreur'),
        ('administrateur', 'Administrateur IIT'),
        ('encadreur_entreprise', 'Encadreur Entreprise'),
        ('entreprise', 'Entreprise'),
    ],
        string='Rôle IIT'
    )

    # ==================== MÉTHODES ====================
    @api.model
    def _get_role_group_map(self):
        return {
            'etudiant': 'iit_gestion_stages.group_etudiant',
            'enseignant': 'iit_gestion_stages.group_enseignant',
            'administrateur': 'iit_gestion_stages.group_administrateur',
            'encadreur_entreprise': 'iit_gestion_stages.group_encadreur_entreprise',
            'entreprise': 'iit_gestion_stages.group_entreprise',
        }

    def affecter_groupe_iit(self):
        role_group_map = self._get_role_group_map()
        for user in self:
            if user.role_iit and user.role_iit in role_group_map:
                group_xml_id = role_group_map[user.role_iit]
                group = self.env.ref(
                    group_xml_id,
                    raise_if_not_found=False
                )
                if group and group not in user.groups_id:
                    user.groups_id = [(4, group.id)]

    def write(self, vals):
        res = super().write(vals)
        if 'role_iit' in vals:
            self.affecter_groupe_iit()
        return res