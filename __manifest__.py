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
        'views/iit_filiere_views.xml',
        'views/iit_annee_academique_views.xml',
        'views/iit_stage_views.xml',
        'views/iit_etudiant_views.xml',
        'views/iit_offre_stage_views.xml',
        'views/iit_candidature_views.xml',
        'views/iit_enseignant_views.xml',
        'views/iit_entreprise_views.xml',
        'views/iit_demande_stage_views.xml',
        'views/iit_rapport_stage_views.xml',
        'views/iit_soutenance_views.xml',
        'views/iit_evaluation_views.xml',
        'views/iit_jury_views.xml',
        'views/iit_menus.xml',
    ],
    'demo': [],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}