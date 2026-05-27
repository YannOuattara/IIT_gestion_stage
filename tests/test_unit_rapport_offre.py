# -*- coding: utf-8 -*-
"""
Tests unitaires — modèles iit.rapport.stage et iit.offre.stage

Couvre iit.rapport.stage :
- Statut initial 'depose'
- valider() : statut passe à 'valide'
- rejeter() : statut passe à 'rejete'
- Contrainte note (0-20)

Couvre iit.offre.stage :
- Contrainte duree > 0
- Contrainte nombre_places > 0
- Contrainte date_limite > date_publication
- Calcul est_expiree (_compute_expiration)
"""

from datetime import date, timedelta

from odoo.exceptions import ValidationError
from odoo.tests.common import tagged

from .common import IitBaseTestCase


@tagged('iit', 'rapport', 'offre', 'unit')
class TestRapportStage(IitBaseTestCase):

    def setUp(self):
        super().setUp()
        self.stage = self._creer_stage()

    def _creer_rapport(self, type_rapport='intermediaire', **kwargs):
        vals = {
            'titre': 'Rapport de test',
            'type_rapport': type_rapport,
            'stage_id': self.stage.id,
        }
        vals.update(kwargs)
        return self.env['iit.rapport.stage'].create(vals)

    def test_statut_initial_depose(self):
        """Le statut initial d'un rapport est 'depose'."""
        rapport = self._creer_rapport()
        self.assertEqual(rapport.statut, 'depose')

    def test_valider(self):
        """valider() passe le statut à 'valide'."""
        rapport = self._creer_rapport()
        rapport.valider()
        self.assertEqual(rapport.statut, 'valide')

    def test_rejeter(self):
        """rejeter() passe le statut à 'rejete'."""
        rapport = self._creer_rapport()
        rapport.rejeter()
        self.assertEqual(rapport.statut, 'rejete')

    def test_note_rapport_valide(self):
        """Une note entre 0 et 20 est acceptée."""
        rapport = self._creer_rapport()
        rapport.note = 14.5
        self.assertEqual(rapport.note, 14.5)

    def test_note_rapport_invalide_superieure(self):
        """Une note > 20 sur un rapport doit lever ValidationError."""
        rapport = self._creer_rapport()
        with self.assertRaises(ValidationError):
            rapport.note = 21.0

    def test_note_rapport_invalide_negative(self):
        """Une note < 0 sur un rapport doit lever ValidationError."""
        rapport = self._creer_rapport()
        with self.assertRaises(ValidationError):
            rapport.note = -0.5

    def test_etudiant_related(self):
        """Le champ etudiant_id est bien calculé depuis le stage."""
        rapport = self._creer_rapport()
        self.assertEqual(rapport.etudiant_id, self.etudiant)

    def test_types_rapport(self):
        """Les deux types de rapport sont acceptés."""
        r1 = self._creer_rapport(type_rapport='intermediaire')
        r2 = self._creer_rapport(
            type_rapport='final',
            titre='Rapport final',
        )
        self.assertEqual(r1.type_rapport, 'intermediaire')
        self.assertEqual(r2.type_rapport, 'final')


@tagged('iit', 'offre', 'unit')
class TestOffreStage(IitBaseTestCase):

    def test_offre_valide(self):
        """Une offre avec des données valides est créée sans erreur."""
        self.assertTrue(self.offre.id)
        self.assertEqual(self.offre.statut, 'ouverte')

    def test_duree_invalide_zero(self):
        """Une offre avec durée = 0 doit lever ValidationError."""
        with self.assertRaises(ValidationError):
            self.env['iit.offre.stage'].create({
                'titre': 'Offre sans durée',
                'domaine': 'autre',
                'duree': 0,
                'date_limite': date.today() + timedelta(days=10),
                'entreprise_id': self.entreprise.id,
            })

    def test_duree_invalide_negative(self):
        """Une offre avec durée négative doit lever ValidationError."""
        with self.assertRaises(ValidationError):
            self.env['iit.offre.stage'].create({
                'titre': 'Offre durée négative',
                'domaine': 'autre',
                'duree': -4,
                'date_limite': date.today() + timedelta(days=10),
                'entreprise_id': self.entreprise.id,
            })

    def test_places_invalides_zero(self):
        """Une offre avec nombre_places = 0 doit lever ValidationError."""
        with self.assertRaises(ValidationError):
            self.env['iit.offre.stage'].create({
                'titre': 'Offre zéro place',
                'domaine': 'autre',
                'duree': 8,
                'date_limite': date.today() + timedelta(days=10),
                'entreprise_id': self.entreprise.id,
                'nombre_places': 0,
            })

    def test_date_limite_avant_publication(self):
        """date_limite <= date_publication doit lever ValidationError."""
        with self.assertRaises(ValidationError):
            self.env['iit.offre.stage'].create({
                'titre': 'Offre date invalide',
                'domaine': 'autre',
                'duree': 8,
                'date_publication': date.today(),
                'date_limite': date.today() - timedelta(days=1),
                'entreprise_id': self.entreprise.id,
            })

    def test_compute_expiration(self):
        """Une offre dont la date limite est dépassée est marquée expirée."""
        offre_expiree = self.env['iit.offre.stage'].create({
            'titre': 'Offre expirée',
            'domaine': 'autre',
            'duree': 8,
            'date_publication': date.today() - timedelta(days=60),
            'date_limite': date.today() - timedelta(days=1),
            'entreprise_id': self.entreprise.id,
        })
        offre_expiree.invalidate_recordset()
        self.assertTrue(
            offre_expiree.est_expiree or offre_expiree.statut == 'expiree',
            "Une offre dont la date limite est passée doit être expirée."
        )

    def test_enterprise_liee(self):
        """L'entreprise est bien liée à l'offre."""
        self.assertEqual(self.offre.entreprise_id, self.entreprise)
