# -*- coding: utf-8 -*-
"""
Tests unitaires — modèle iit.evaluation

Couvre :
- Calcul de la note calculée (_compute_note_calculee) : moyenne des 8 critères * 4
- Calcul de l'appréciation (_compute_appreciation) à partir de note_globale
- Contrainte note_travail / note_comportement / note_competences (0-20)
- Statut initial 'brouillon'
"""

from odoo.exceptions import ValidationError
from odoo.tests.common import tagged

from .common import IitBaseTestCase


@tagged('iit', 'evaluation', 'unit')
class TestEvaluation(IitBaseTestCase):

    def setUp(self):
        super().setUp()
        self.stage = self._creer_stage()

    def _creer_evaluation(self, type_eval='professionnelle', **criteres):
        """Crée une évaluation portail avec les 8 critères spécifiés."""
        vals = {
            'type_evaluation': type_eval,
            'stage_id': self.stage.id,
            'note_outils': 3,
            'note_qualite': 3,
            'note_autonomie': 3,
            'note_resolution': 3,
            'note_ponctualite': 3,
            'note_delais': 3,
            'note_integration': 3,
            'note_communication': 3,
        }
        vals.update(criteres)
        return self.env['iit.evaluation'].create(vals)

    def test_statut_initial_brouillon(self):
        """Le statut par défaut est 'brouillon'."""
        eval_ = self._creer_evaluation()
        self.assertEqual(eval_.statut, 'brouillon')

    def test_note_calculee_tous_a_trois(self):
        """8 critères à 3/5 donnent une note calculée de 3 * 4 = 12.0."""
        eval_ = self._creer_evaluation()
        self.assertAlmostEqual(eval_.note_calculee, 12.0, places=1)

    def test_note_calculee_tous_a_cinq(self):
        """8 critères à 5/5 donnent une note calculée de 5 * 4 = 20.0."""
        eval_ = self._creer_evaluation(
            note_outils=5, note_qualite=5, note_autonomie=5, note_resolution=5,
            note_ponctualite=5, note_delais=5, note_integration=5, note_communication=5,
        )
        self.assertAlmostEqual(eval_.note_calculee, 20.0, places=1)

    def test_note_calculee_tous_a_zero(self):
        """8 critères à 0 donnent une note calculée de 0."""
        eval_ = self._creer_evaluation(
            note_outils=0, note_qualite=0, note_autonomie=0, note_resolution=0,
            note_ponctualite=0, note_delais=0, note_integration=0, note_communication=0,
        )
        self.assertAlmostEqual(eval_.note_calculee, 0.0, places=1)

    def test_note_calculee_valeurs_mixtes(self):
        """Moyenne de 2 et 4 sur les 8 critères = 3.0 * 4 = 12.0."""
        eval_ = self._creer_evaluation(
            note_outils=4, note_qualite=4, note_autonomie=4, note_resolution=4,
            note_ponctualite=2, note_delais=2, note_integration=2, note_communication=2,
        )
        self.assertAlmostEqual(eval_.note_calculee, 12.0, places=1)

    def test_note_travail_invalide(self):
        """note_travail > 20 doit lever ValidationError."""
        with self.assertRaises(ValidationError):
            self.env['iit.evaluation'].create({
                'type_evaluation': 'academique',
                'stage_id': self.stage.id,
                'note_travail': 25.0,
            })

    def test_note_comportement_invalide(self):
        """note_comportement < 0 doit lever ValidationError."""
        with self.assertRaises(ValidationError):
            self.env['iit.evaluation'].create({
                'type_evaluation': 'academique',
                'stage_id': self.stage.id,
                'note_comportement': -5.0,
            })

    def test_note_competences_invalide(self):
        """note_competences > 20 doit lever ValidationError."""
        with self.assertRaises(ValidationError):
            self.env['iit.evaluation'].create({
                'type_evaluation': 'academique',
                'stage_id': self.stage.id,
                'note_competences': 21.0,
            })

    def test_appreciation_insuffisant(self):
        """note_globale < 10 donne appréciation 'insuffisant' ou 'passable'."""
        eval_ = self.env['iit.evaluation'].create({
            'type_evaluation': 'academique',
            'stage_id': self.stage.id,
            'note_travail': 5.0,
            'note_comportement': 5.0,
            'note_competences': 5.0,
        })
        self.assertIn(eval_.appreciation, ['insuffisant', 'passable'])

    def test_appreciation_excellent(self):
        """note_globale >= 18 donne appréciation 'excellent' ou 'tres_bien'."""
        eval_ = self.env['iit.evaluation'].create({
            'type_evaluation': 'academique',
            'stage_id': self.stage.id,
            'note_travail': 19.0,
            'note_comportement': 19.0,
            'note_competences': 19.0,
        })
        self.assertIn(eval_.appreciation, ['excellent', 'tres_bien'])

    def test_relation_stage(self):
        """L'évaluation est bien rattachée au stage."""
        eval_ = self._creer_evaluation()
        self.assertEqual(eval_.stage_id, self.stage)
