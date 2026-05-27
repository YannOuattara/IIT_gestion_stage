# -*- coding: utf-8 -*-
"""
Tests unitaires — modèle iit.etudiant

Couvre :
- Calcul du nom complet (_compute_name)
- Génération automatique du matricule
- Contrainte d'unicité du matricule
- Contrainte de la filière (duree_stage_requise > 0)
"""

from odoo.exceptions import ValidationError
from odoo.tests.common import tagged

from .common import IitBaseTestCase


@tagged('iit', 'etudiant', 'unit')
class TestEtudiant(IitBaseTestCase):

    def test_compute_name(self):
        """Le nom complet est calculé sous la forme 'Nom Prénom'."""
        self.assertEqual(self.etudiant.name, 'Kouassi Adjoua Marie')

    def test_compute_name_updated_on_write(self):
        """Modifier le prénom recalcule le nom complet."""
        self.etudiant.prenom = 'Awa'
        self.assertEqual(self.etudiant.name, 'Kouassi Awa')

    def test_matricule_generated_on_create(self):
        """Un matricule non vide est généré à la création."""
        self.assertTrue(
            self.etudiant.matricule,
            "Le matricule doit être généré automatiquement à la création."
        )

    def test_matricule_unique(self):
        """Deux étudiants ne peuvent pas avoir le même matricule (contrainte SQL)."""
        matricule_existant = self.etudiant.matricule
        # Forcer le même matricule via write bypass — la contrainte SQL doit bloquer
        with self.assertRaises(Exception):
            self.env['iit.etudiant'].create({
                'nom': 'Diallo',
                'prenom': 'Fatou',
                'niveau': 'l3',
                'filiere_id': self.filiere.id,
                'matricule': matricule_existant,
            })

    def test_niveau_selection(self):
        """Le niveau doit être dans la liste autorisée."""
        etudiant2 = self.env['iit.etudiant'].create({
            'nom': 'Yao',
            'prenom': 'Koffi',
            'niveau': 'm2',
            'filiere_id': self.filiere.id,
        })
        self.assertEqual(etudiant2.niveau, 'm2')

    def test_filiere_duree_stage_invalide(self):
        """La filière ne peut pas avoir une durée de stage <= 0."""
        with self.assertRaises(ValidationError):
            self.env['iit.filiere'].create({
                'nom': 'Filière invalide',
                'universite_id': self.universite.id,
                'duree_stage_requise': 0,
            })

    def test_annee_academique_assignee(self):
        """L'année académique est correctement assignée à l'étudiant."""
        self.assertEqual(self.etudiant.annee_academique_id, self.annee)
