# -*- coding: utf-8 -*-
"""
Base commune pour les tests du module iit_gestion_stages.

Fournit un setUp complet avec toutes les données de référence nécessaires :
université, filière, année académique, étudiant, enseignant, entreprise,
encadreur et offre de stage.
"""

from datetime import date, timedelta

from odoo.tests.common import TransactionCase


class IitBaseTestCase(TransactionCase):
    """Classe de base avec données partagées pour tous les tests unitaires."""

    def setUp(self):
        super().setUp()

        # --- Université ---
        self.universite = self.env['iit.universite'].create({
            'nom': 'Institut Ivoirien de Technologie (Test)',
            'sigle': 'IIT',
            'ville': 'Grand-Bassam',
            'pays': "Côte d'Ivoire",
        })

        # --- Filière ---
        self.filiere = self.env['iit.filiere'].create({
            'nom': 'Informatique et Réseaux',
            'universite_id': self.universite.id,
            'duree_stage_requise': 8,
        })

        # --- Année académique active ---
        self.annee = self.env['iit.annee.academique'].create({
            'libelle': '2024-2025 (Test)',
            'date_debut': date(2024, 9, 1),
            'date_fin': date(2025, 7, 31),
            'universite_id': self.universite.id,
            'est_active': True,
        })

        # --- Étudiant (sans email pour éviter la création auto d'utilisateur) ---
        self.etudiant = self.env['iit.etudiant'].create({
            'nom': 'Kouassi',
            'prenom': 'Adjoua Marie',
            'niveau': 'l3',
            'filiere_id': self.filiere.id,
            'annee_academique_id': self.annee.id,
        })

        # --- Enseignant ---
        self.enseignant = self.env['iit.enseignant'].create({
            'nom': 'Bamba',
            'prenom': 'Drissa',
            'specialite': 'Génie logiciel',
            'nombre_max_etudiants': 5,
        })

        # --- Entreprise (sans email pour éviter la création auto d'utilisateur) ---
        self.entreprise = self.env['iit.entreprise'].create({
            'nom': 'TechCorp CI (Test)',
            'ville': 'Abidjan',
        })

        # --- Encadreur entreprise ---
        self.encadreur = self.env['iit.encadreur.entreprise'].create({
            'nom': 'Traoré',
            'prenom': 'Mamadou',
            'poste': 'Directeur technique',
            'entreprise_id': self.entreprise.id,
        })

        # --- Offre de stage ---
        self.offre = self.env['iit.offre.stage'].create({
            'titre': 'Développement application web',
            'domaine': 'developpement_web',
            'duree': 8,
            'date_limite': date.today() + timedelta(days=30),
            'entreprise_id': self.entreprise.id,
            'nombre_places': 2,
        })

    def _creer_stage(self, sujet='Stage test', jours=90, statut='planifie'):
        """Helper : crée un stage valide rattaché aux fixtures de base."""
        debut = date.today()
        fin = debut + timedelta(days=jours)
        return self.env['iit.stage'].create({
            'sujet': sujet,
            'etudiant_id': self.etudiant.id,
            'entreprise_id': self.entreprise.id,
            'date_debut': debut,
            'date_fin': fin,
            'statut': statut,
            'annee_academique_id': self.annee.id,
        })
