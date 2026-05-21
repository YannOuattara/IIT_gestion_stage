# -*- coding: utf-8 -*-
# from odoo import http


# class IitGestionStages(http.Controller):
#     @http.route('/iit_gestion_stages/iit_gestion_stages', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/iit_gestion_stages/iit_gestion_stages/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('iit_gestion_stages.listing', {
#             'root': '/iit_gestion_stages/iit_gestion_stages',
#             'objects': http.request.env['iit_gestion_stages.iit_gestion_stages'].search([]),
#         })

#     @http.route('/iit_gestion_stages/iit_gestion_stages/objects/<model("iit_gestion_stages.iit_gestion_stages"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('iit_gestion_stages.object', {
#             'object': obj
#         })

