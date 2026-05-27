# -*- coding: utf-8 -*-
"""
Tests unitaires — modèle iit.candidature

Couvre :
- Contrainte d'unicité (etudiant_id, offre_id)
- Statut initial 'soumise'
- accepter() : crée un stage + dossier, refuse les autres candidatures
- accepter() : refuse si l'étudiant a déjà un stage actif
- refuser() : passe le statut à 'refusee'
- annuler() : passe le statut à 'annulee'
"""

from datetime import date, timedelta

from odoo.tests.common import tagged

from .common import IitBaseTestCase


@tagged('iit', 'candidature', 'unit')
class TestCandidature(IitBaseTestCase):

    def _creer_candidature(self, etudiant=None, offre=None):
        """Crée une candidature valide avec les fixtures de base."""
        return self.env['iit.candidature'].create({
            'etudiant_id': (etudiant or self.etudiant).id,
            'offre_id': (offre or self.offre).id,
        })

    def test_statut_initial_soumise(self):
        """Le statut par défaut à la création est 'soumise'."""
        cand = self._creer_candidature()
        self.assertEqual(cand.statut, 'soumise')

    def test_unicite_etudiant_offre(self):
        """Un étudiant ne peut pas postuler deux fois à la même offre."""
        self._creer_candidature()
        with self.assertRaises(Exception):
            self._creer_candidature()

    def test_reference_generee(self):
        """La référence est générée automatiquement (différente de 'Nouveau')."""
        cand = self._creer_candidature()
        self.assertTrue(cand.reference)
        self.assertNotEqual(cand.reference, 'Nouveau')

    def test_accepter_cree_stage(self):
        """accepter() crée automatiquement un stage pour l'étudiant."""
        cand = self._creer_candidature()
        cand.accepter()

        self.assertEqual(cand.statut, 'acceptee')
        stage = self.env['iit.stage'].search([
            ('etudiant_id', '=', self.etudiant.id),
            ('entreprise_id', '=', self.entreprise.id),
        ], limit=1)
        self.assertTrue(stage, "Un stage doit être créé après acceptation.")

    def test_accepter_cree_dossier(self):
        """accepter() crée automatiquement un dossier de stage."""
        cand = self._creer_candidature()
        cand.accepter()

        stage = self.env['iit.stage'].search([
            ('etudiant_id', '=', self.etudiant.id),
        ], limit=1)
        dossier = self.env['iit.dossier.stage'].search([
            ('stage_id', '=', stage.id),
        ], limit=1)
        self.assertTrue(dossier, "Un dossier de stage doit être créé après acceptation.")

    def test_accepter_refuse_autres_candidatures(self):
        """accepter() refuse automatiquement les autres candidatures en cours."""
        # Créer une 2e offre
        offre2 = self.env['iit.offre.stage'].create({
            'titre': 'Deuxième offre',
            'domaine': 'reseaux',
            'duree': 12,
            'date_limite': date.today() + timedelta(days=20),
            'entreprise_id': self.entreprise.id,
        })
        # Créer une 2e entreprise pour que le stage ne soit pas dupliqué
        entreprise2 = self.env['iit.entreprise'].create({
            'nom': 'Entreprise Deux (Test)',
        })
        offre2.entreprise_id = entreprise2.id

        cand1 = self._creer_candidature()
        cand2 = self.env['iit.candidature'].create({
            'etudiant_id': self.etudiant.id,
            'offre_id': offre2.id,
        })

        cand1.accepter()

        cand2.invalidate_recordset()
        self.assertEqual(
            cand2.statut, 'refusee',
            "Les autres candidatures doivent être refusées automatiquement."
        )

    def test_accepter_avec_stage_actif_existant(self):
        """accepter() refuse si l'étudiant a déjà un stage actif."""
        # Créer un stage actif manuellement
        self.env['iit.stage'].create({
            'sujet': 'Stage déjà en cours',
            'etudiant_id': self.etudiant.id,
            'entreprise_id': self.entreprise.id,
            'date_debut': date.today(),
            'date_fin': date.today() + timedelta(days=90),
            'statut': 'en_cours',
        })

        # Créer une 2e entreprise et offre
        entreprise2 = self.env['iit.entreprise'].create({'nom': 'Autre Corp (Test)'})
        offre2 = self.env['iit.offre.stage'].create({
            'titre': 'Autre offre',
            'domaine': 'autre',
            'duree': 8,
            'date_limite': date.today() + timedelta(days=15),
            'entreprise_id': entreprise2.id,
        })
        cand = self.env['iit.candidature'].create({
            'etudiant_id': self.etudiant.id,
            'offre_id': offre2.id,
        })
        cand.accepter()

        self.assertEqual(
            cand.statut, 'refusee',
            "La candidature doit être refusée si l'étudiant a déjà un stage actif."
        )

    def test_refuser(self):
        """refuser() passe le statut à 'refusee' et enregistre la date de réponse."""
        cand = self._creer_candidature()
        cand.refuser()
        self.assertEqual(cand.statut, 'refusee')
        self.assertTrue(cand.date_reponse)

    def test_annuler(self):
        """annuler() passe le statut à 'annulee'."""
        cand = self._creer_candidature()
        cand.annuler()
        self.assertEqual(cand.statut, 'annulee')
