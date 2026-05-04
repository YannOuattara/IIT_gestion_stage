# -*- coding: utf-8 -*-
{
    'name': 'IIT Gestion des Stages',
    'version': '17.0.1.0.0',
    'category': 'Education',
    'summary': 'Plateforme de gestion des stages universitaires - IIT Grand-Bassam',
    'description': """
        Module de gestion des stages universitaires de l'Institut Ivoirien de Technologie.
        Permet de gérer les offres de stage, les candidatures, les conventions,
        le suivi pédagogique, les rapports et les soutenances.
    """,
    'author': 'Ouattara Yann Cédric Emmanuel',
    'website': 'https://www.iit.ci',
    'depends': [
        'base',
        'mail',
        'web',
    ],
    'data': [
        'security/iit_security.xml',
        'security/ir.model.access.csv',
        'views/iit_universite_views.xml',
        'views/iit_menus.xml',
    ],
    'demo': [],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}