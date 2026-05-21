# -*- coding: utf-8 -*-

# from odoo import models, fields, api


# class iit_gestion_stages(models.Model):
#     _name = 'iit_gestion_stages.iit_gestion_stages'
#     _description = 'iit_gestion_stages.iit_gestion_stages'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100

