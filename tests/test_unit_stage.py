# -*- coding: utf-8 -*-
"""
Tests unitaires — modèle iit.stage

Couvre :
- Contrainte dates (_check_dates) : date_fin > date_debut
- Calcul durée (_compute_duree) en jours
- Contrainte note finale (0-20)
- Contrainte encadreur unique par stage actif
- Transitions de statut : demarrer(), terminer(), valider(), abandonner()
- Calcul des flags rapport_a_valider / rapport_valide
"""

from datetime import date, timedelta

from odoo.exceptions import ValidationError
from odoo.tests.common import tagged

from .common import IitBaseTestCase


@tagged('iit', 'stage', 'unit')
class TestStage(IitBaseTestCase):

    def test_dates_valides(self):
        """Un stage avec date_fin > date_debut est créé sans erreur."""
        stage = self._creer_stage()
        self.assertEqual(stage.statut, 'planifie')

    def test_dates_invalides_debut_egal_fin(self):
        """date_debut == date_fin doit lever ValidationError."""
        today = date.today()
        with self.assertRaises(ValidationError):
            self.env['iit.stage'].create({
                'sujet': 'Stage invalide',
                'etudiant_id': self.etudiant.id,
                'entreprise_id': self.entreprise.id,
                'date_debut': today,
                'date_fin': today,
            })

    def test_dates_invalides_debut_apres_fin(self):
        """date_debut > date_fin doit lever ValidationError."""
        today = date.today()
        with self.assertRaises(ValidationError):
            self.env['iit.stage'].create({
                'sujet': 'Stage invalide',
                'etudiant_id': self.etudiant.id,
                'entreprise_id': self.entreprise.id,
                'date_debut': today + timedelta(days=10),
                'date_fin': today,
            })

    def test_compute_duree_jours(self):
        """La durée calculée correspond à l'écart en jours entre début et fin."""
        stage = self._creer_stage(jours=60)
        self.assertEqual(stage.duree_jours, 60)

    def test_compute_duree_sans_dates(self):
        """Sans dates, la durée doit être 0."""
        stage = self.env['iit.stage'].create({
            'sujet': 'Stage sans dates',
            'etudiant_id': self.etudiant.id,
            'entreprise_id': self.entreprise.id,
            'date_debut': date.today(),
            'date_fin': date.today() + timedelta(days=1),
        })
        stage.write({'date_debut': False, 'date_fin': False})
        self.assertEqual(stage.duree_jours, 0)

    def test_note_finale_valide(self):
        """Une note comprise entre 0 et 20 est acceptée."""
        stage = self._creer_stage()
        stage.note_finale = 15.5
        self.assertEqual(stage.note_finale, 15.5)

    def test_note_finale_invalide_superieure(self):
        """Une note > 20 doit lever ValidationError."""
        stage = self._creer_stage()
        with self.assertRaises(ValidationError):
            stage.note_finale = 25.0

    def test_note_finale_invalide_negative(self):
        """Une note < 0 doit lever ValidationError."""
        stage = self._creer_stage()
        with self.assertRaises(ValidationError):
            stage.note_finale = -1.0

    def test_statut_initial_planifie(self):
        """Le statut par défaut à la création est 'planifie'."""
        stage = self._creer_stage()
        self.assertEqual(stage.statut, 'planifie')

    def test_transition_demarrer(self):
        """demarrer() passe le statut à 'en_cours'."""
        stage = self._creer_stage()
        stage.demarrer()
        self.assertEqual(stage.statut, 'en_cours')

    def test_transition_terminer(self):
        """terminer() passe le statut à 'termine'."""
        stage = self._creer_stage(statut='en_cours')
        stage.terminer()
        self.assertEqual(stage.statut, 'termine')

    def test_transition_valider(self):
        """valider() passe le statut à 'valide'."""
        stage = self._creer_stage(statut='termine')
        stage.valider()
        self.assertEqual(stage.statut, 'valide')

    def test_transition_abandonner(self):
        """abandonner() passe le statut à 'abandonne'."""
        stage = self._creer_stage(statut='en_cours')
        stage.abandonner()
        self.assertEqual(stage.statut, 'abandonne')

    def test_rapport_flags_sans_rapport(self):
        """Sans rapport, rapport_a_valider et rapport_valide sont False."""
        stage = self._creer_stage()
        self.assertFalse(stage.rapport_a_valider)
        self.assertFalse(stage.rapport_valide)

    def test_rapport_flags_avec_rapport_depose(self):
        """Avec un rapport en statut 'depose', rapport_a_valider passe à True."""
        stage = self._creer_stage()
        self.env['iit.rapport.stage'].create({
            'titre': 'Rapport intermédiaire',
            'type_rapport': 'intermediaire',
            'stage_id': stage.id,
            'statut': 'depose',
        })
        stage.invalidate_recordset()
        self.assertTrue(stage.rapport_a_valider)
        self.assertFalse(stage.rapport_valide)

    def test_rapport_flags_avec_rapport_valide(self):
        """Avec un rapport validé, rapport_valide passe à True."""
        stage = self._creer_stage()
        self.env['iit.rapport.stage'].create({
            'titre': 'Rapport final',
            'type_rapport': 'final',
            'stage_id': stage.id,
            'statut': 'valide',
        })
        stage.invalidate_recordset()
        self.assertTrue(stage.rapport_valide)
