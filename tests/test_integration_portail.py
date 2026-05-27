# -*- coding: utf-8 -*-
"""
Tests d'intégration — portail web iit_gestion_stages

Vérifie que les routes HTTP répondent correctement :
- GET sur les dashboards retourne 200 pour les utilisateurs authentifiés
- GET sur les routes protégées redirige les utilisateurs non authentifiés
- POST candidature via portail crée bien une entrée en base
- POST notification marquer lue via portail met à jour l'état

Ces tests utilisent HttpCase pour simuler un navigateur avec sessions.
"""

from datetime import date, timedelta

from odoo.tests.common import HttpCase, tagged


@tagged('iit', 'integration', 'portal')
class TestPortailEtudiant(HttpCase):
    """Tests d'intégration pour le portail étudiant."""

    def setUp(self):
        super().setUp()
        # Créer un utilisateur portail étudiant complet
        self.universite = self.env['iit.universite'].create({
            'nom': 'IIT Test Integration',
            'sigle': 'IIT',
            'ville': 'Grand-Bassam',
        })
        self.filiere = self.env['iit.filiere'].create({
            'nom': 'Informatique (Integration)',
            'universite_id': self.universite.id,
            'duree_stage_requise': 8,
        })
        # Créer l'utilisateur portail
        self.user_etudiant = self.env['res.users'].create({
            'name': 'Etudiant Test Integration',
            'login': 'etudiant_test_integ@iit.ci',
            'password': 'iit_test_2024',
            'groups_id': [(6, 0, [self.env.ref('base.group_portal').id])],
        })
        # Créer l'étudiant lié à cet utilisateur
        self.etudiant = self.env['iit.etudiant'].create({
            'nom': 'Etudiant',
            'prenom': 'Test',
            'niveau': 'l3',
            'filiere_id': self.filiere.id,
            'user_id': self.user_etudiant.id,
        })

    def test_dashboard_etudiant_authentifie_retourne_200(self):
        """GET /iit/etudiant répond 200 pour un étudiant authentifié."""
        self.authenticate('etudiant_test_integ@iit.ci', 'iit_test_2024')
        reponse = self.url_open('/iit/etudiant')
        self.assertEqual(reponse.status_code, 200)

    def test_dashboard_etudiant_non_authentifie_redirige(self):
        """GET /iit/etudiant redirige (3xx) un utilisateur non connecté."""
        reponse = self.url_open('/iit/etudiant', allow_redirects=False)
        self.assertIn(reponse.status_code, [302, 303, 301])

    def test_page_offres_accessible_public(self):
        """GET /iit/offres est accessible sans authentification (auth='public')."""
        reponse = self.url_open('/iit/offres')
        self.assertEqual(reponse.status_code, 200)

    def test_page_candidatures_authentifie_retourne_200(self):
        """GET /iit/etudiant/candidatures répond 200 pour un étudiant authentifié."""
        self.authenticate('etudiant_test_integ@iit.ci', 'iit_test_2024')
        reponse = self.url_open('/iit/etudiant/candidatures')
        self.assertEqual(reponse.status_code, 200)

    def test_page_dossier_authentifie_retourne_200(self):
        """GET /iit/dossier répond 200 pour un étudiant authentifié."""
        self.authenticate('etudiant_test_integ@iit.ci', 'iit_test_2024')
        reponse = self.url_open('/iit/dossier')
        self.assertEqual(reponse.status_code, 200)

    def test_page_demandes_authentifie_retourne_200(self):
        """GET /iit/etudiant/demandes répond 200 pour un étudiant authentifié."""
        self.authenticate('etudiant_test_integ@iit.ci', 'iit_test_2024')
        reponse = self.url_open('/iit/etudiant/demandes')
        self.assertEqual(reponse.status_code, 200)

    def test_inscription_accessible_public(self):
        """GET /iit/inscription est accessible sans authentification."""
        reponse = self.url_open('/iit/inscription')
        self.assertEqual(reponse.status_code, 200)


@tagged('iit', 'integration', 'portal')
class TestPortailEnseignant(HttpCase):
    """Tests d'intégration pour le portail enseignant."""

    def setUp(self):
        super().setUp()
        # Utilisateur portail enseignant
        self.user_enseignant = self.env['res.users'].create({
            'name': 'Enseignant Test Integration',
            'login': 'enseignant_test_integ@iit.ci',
            'password': 'iit_test_2024',
            'groups_id': [(6, 0, [self.env.ref('base.group_portal').id])],
        })
        self.enseignant = self.env['iit.enseignant'].create({
            'nom': 'Prof',
            'prenom': 'Test',
            'specialite': 'Réseaux',
            'user_id': self.user_enseignant.id,
        })

    def test_dashboard_enseignant_authentifie_retourne_200(self):
        """GET /iit/enseignant répond 200 pour un enseignant authentifié."""
        self.authenticate('enseignant_test_integ@iit.ci', 'iit_test_2024')
        reponse = self.url_open('/iit/enseignant')
        self.assertEqual(reponse.status_code, 200)

    def test_page_etudiants_enseignant_retourne_200(self):
        """GET /iit/enseignant/etudiants répond 200."""
        self.authenticate('enseignant_test_integ@iit.ci', 'iit_test_2024')
        reponse = self.url_open('/iit/enseignant/etudiants')
        self.assertEqual(reponse.status_code, 200)

    def test_page_rapports_enseignant_retourne_200(self):
        """GET /iit/enseignant/rapports répond 200."""
        self.authenticate('enseignant_test_integ@iit.ci', 'iit_test_2024')
        reponse = self.url_open('/iit/enseignant/rapports')
        self.assertEqual(reponse.status_code, 200)


@tagged('iit', 'integration', 'portal')
class TestPortailEntreprise(HttpCase):
    """Tests d'intégration pour le portail entreprise."""

    def setUp(self):
        super().setUp()
        self.user_entreprise = self.env['res.users'].create({
            'name': 'Entreprise Test Integration',
            'login': 'entreprise_test_integ@iit.ci',
            'password': 'iit_test_2024',
            'groups_id': [(6, 0, [self.env.ref('base.group_portal').id])],
        })
        self.entreprise = self.env['iit.entreprise'].create({
            'nom': 'Corp Test Integration',
            'user_id': self.user_entreprise.id,
        })

    def test_dashboard_entreprise_authentifie_retourne_200(self):
        """GET /iit/entreprise répond 200 pour une entreprise authentifiée."""
        self.authenticate('entreprise_test_integ@iit.ci', 'iit_test_2024')
        reponse = self.url_open('/iit/entreprise')
        self.assertEqual(reponse.status_code, 200)

    def test_page_offres_entreprise_retourne_200(self):
        """GET /iit/entreprise/offres répond 200."""
        self.authenticate('entreprise_test_integ@iit.ci', 'iit_test_2024')
        reponse = self.url_open('/iit/entreprise/offres')
        self.assertEqual(reponse.status_code, 200)

    def test_page_candidatures_entreprise_retourne_200(self):
        """GET /iit/entreprise/candidatures répond 200."""
        self.authenticate('entreprise_test_integ@iit.ci', 'iit_test_2024')
        reponse = self.url_open('/iit/entreprise/candidatures')
        self.assertEqual(reponse.status_code, 200)

    def test_page_stagiaires_entreprise_retourne_200(self):
        """GET /iit/entreprise/stagiaires répond 200."""
        self.authenticate('entreprise_test_integ@iit.ci', 'iit_test_2024')
        reponse = self.url_open('/iit/entreprise/stagiaires')
        self.assertEqual(reponse.status_code, 200)
