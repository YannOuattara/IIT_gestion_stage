# -*- coding: utf-8 -*-
"""
Tests d'acceptation utilisateur (UAT) — flux complet de gestion de stage

Simule le cycle de vie complet d'un stage, de la candidature à la validation finale,
en jouant le rôle de chaque acteur (étudiant, entreprise, enseignant, encadreur).

Scénario en 9 étapes :
    1. L'étudiant postule à une offre de stage
    2. L'entreprise examine et accepte la candidature
    3. Un stage et un dossier sont automatiquement créés
    4. Le stage est démarré (statut en_cours)
    5. L'étudiant dépose un rapport intermédiaire
    6. L'enseignant valide le rapport intermédiaire
    7. L'étudiant dépose le rapport final
    8. L'enseignant valide le rapport final et attribue une note
    9. Le stage est terminé et validé avec une note finale
"""

from datetime import date, timedelta

from odoo.tests.common import TransactionCase, tagged

from .common import IitBaseTestCase


@tagged('iit', 'uat', 'flux_complet')
class TestFluxCompletStage(IitBaseTestCase):
    """
    Test d'acceptation du flux complet : candidature → validation finale.
    Chaque méthode de test couvre une étape du cycle de vie.
    """

    def test_01_etudiant_postule_a_offre(self):
        """
        ETAPE 1 (Etudiant) : L'étudiant soumet une candidature à une offre.
        Résultat attendu : candidature créée avec statut 'soumise'.
        """
        candidature = self.env['iit.candidature'].create({
            'etudiant_id': self.etudiant.id,
            'offre_id': self.offre.id,
            'lettre_motivation': "Je suis très motivé par ce stage en développement web.",
        })
        self.assertEqual(candidature.statut, 'soumise')
        self.assertTrue(candidature.reference)
        self.assertEqual(candidature.etudiant_id, self.etudiant)
        self.assertEqual(candidature.offre_id, self.offre)

    def test_02_entreprise_accepte_candidature(self):
        """
        ETAPE 2 (Entreprise) : L'entreprise accepte la candidature.
        Résultat attendu : statut 'acceptee', stage créé automatiquement.
        """
        candidature = self.env['iit.candidature'].create({
            'etudiant_id': self.etudiant.id,
            'offre_id': self.offre.id,
        })
        candidature.accepter()

        self.assertEqual(candidature.statut, 'acceptee')
        self.assertTrue(candidature.date_reponse)

    def test_03_stage_cree_automatiquement(self):
        """
        ETAPE 3 (Système) : Un stage est créé automatiquement après acceptation.
        Résultat attendu : stage planifié pour cet étudiant dans cette entreprise.
        """
        candidature = self.env['iit.candidature'].create({
            'etudiant_id': self.etudiant.id,
            'offre_id': self.offre.id,
        })
        candidature.accepter()

        stage = self.env['iit.stage'].search([
            ('etudiant_id', '=', self.etudiant.id),
            ('entreprise_id', '=', self.entreprise.id),
        ], limit=1)
        self.assertTrue(stage, "Un stage doit être créé automatiquement.")
        self.assertEqual(stage.statut, 'planifie')
        self.assertTrue(stage.date_debut)
        self.assertTrue(stage.date_fin)
        self.assertGreater(stage.date_fin, stage.date_debut)

    def test_04_dossier_cree_automatiquement(self):
        """
        ETAPE 3b (Système) : Un dossier de stage est créé avec le stage.
        Résultat attendu : dossier avec statut 'incomplet' lié au stage.
        """
        candidature = self.env['iit.candidature'].create({
            'etudiant_id': self.etudiant.id,
            'offre_id': self.offre.id,
        })
        candidature.accepter()

        stage = self.env['iit.stage'].search([
            ('etudiant_id', '=', self.etudiant.id),
        ], limit=1)
        dossier = self.env['iit.dossier.stage'].search([
            ('stage_id', '=', stage.id),
        ], limit=1)
        self.assertTrue(dossier, "Un dossier doit être créé automatiquement.")
        self.assertEqual(dossier.statut, 'incomplet')

    def test_05_stage_demarre(self):
        """
        ETAPE 4 (Entreprise/Admin) : Le stage est démarré.
        Résultat attendu : statut passe à 'en_cours'.
        """
        stage = self._creer_stage(statut='planifie')
        stage.demarrer()
        self.assertEqual(stage.statut, 'en_cours')

    def test_06_etudiant_depose_rapport_intermediaire(self):
        """
        ETAPE 5 (Etudiant) : L'étudiant dépose son rapport intermédiaire.
        Résultat attendu : rapport créé avec statut 'depose'.
        """
        stage = self._creer_stage(statut='en_cours')
        rapport = self.env['iit.rapport.stage'].create({
            'titre': 'Rapport intermédiaire - Avancement',
            'type_rapport': 'intermediaire',
            'stage_id': stage.id,
            'resume': 'Présentation des travaux réalisés au cours des 4 premières semaines.',
        })
        self.assertEqual(rapport.statut, 'depose')
        self.assertEqual(rapport.type_rapport, 'intermediaire')
        self.assertEqual(rapport.etudiant_id, self.etudiant)

    def test_07_enseignant_valide_rapport_intermediaire(self):
        """
        ETAPE 6 (Enseignant) : L'enseignant valide le rapport intermédiaire.
        Résultat attendu : statut du rapport passe à 'valide'.
        """
        stage = self._creer_stage(statut='en_cours')
        rapport = self.env['iit.rapport.stage'].create({
            'titre': 'Rapport intermédiaire',
            'type_rapport': 'intermediaire',
            'stage_id': stage.id,
        })
        rapport.valider()
        self.assertEqual(rapport.statut, 'valide')

    def test_08_etudiant_depose_rapport_final(self):
        """
        ETAPE 7 (Etudiant) : L'étudiant dépose son rapport final.
        Résultat attendu : rapport final créé avec statut 'depose'.
        """
        stage = self._creer_stage(statut='en_cours')
        rapport_final = self.env['iit.rapport.stage'].create({
            'titre': 'Rapport final - Bilan de stage',
            'type_rapport': 'final',
            'stage_id': stage.id,
            'resume': 'Bilan complet du stage de 8 semaines.',
        })
        self.assertEqual(rapport_final.statut, 'depose')
        self.assertEqual(rapport_final.type_rapport, 'final')

    def test_09_enseignant_valide_rapport_final_avec_note(self):
        """
        ETAPE 8 (Enseignant) : L'enseignant valide le rapport final avec une note.
        Résultat attendu : statut 'valide', note entre 0 et 20.
        """
        stage = self._creer_stage(statut='en_cours')
        rapport_final = self.env['iit.rapport.stage'].create({
            'titre': 'Rapport final',
            'type_rapport': 'final',
            'stage_id': stage.id,
        })
        rapport_final.write({'note': 16.0})
        rapport_final.valider()

        self.assertEqual(rapport_final.statut, 'valide')
        self.assertEqual(rapport_final.note, 16.0)

    def test_10_stage_termine_et_valide(self):
        """
        ETAPE 9 (Admin) : Le stage est terminé puis validé avec une note finale.
        Résultat attendu : statut 'valide', note_finale enregistrée.
        """
        stage = self._creer_stage(statut='en_cours')
        stage.terminer()
        self.assertEqual(stage.statut, 'termine')

        stage.write({'note_finale': 15.5})
        stage.valider()
        self.assertEqual(stage.statut, 'valide')
        self.assertEqual(stage.note_finale, 15.5)

    def test_flux_complet_enchaîne(self):
        """
        Scénario bout en bout : candidature → acceptation → stage → rapport → validation.
        Vérifie l'enchaînement cohérent de toutes les étapes dans une seule transaction.
        """
        # Etape 1 : Candidature
        candidature = self.env['iit.candidature'].create({
            'etudiant_id': self.etudiant.id,
            'offre_id': self.offre.id,
            'lettre_motivation': 'Lettre de motivation complète.',
        })
        self.assertEqual(candidature.statut, 'soumise')

        # Etape 2 : Acceptation → stage créé automatiquement
        candidature.accepter()
        self.assertEqual(candidature.statut, 'acceptee')
        stage = self.env['iit.stage'].search([
            ('etudiant_id', '=', self.etudiant.id),
        ], limit=1)
        self.assertTrue(stage)

        # Etape 3 : Démarrage du stage
        stage.demarrer()
        self.assertEqual(stage.statut, 'en_cours')

        # Etape 4 : Dépôt rapport intermédiaire
        r_inter = self.env['iit.rapport.stage'].create({
            'titre': 'Rapport intermédiaire',
            'type_rapport': 'intermediaire',
            'stage_id': stage.id,
        })
        r_inter.valider()
        self.assertEqual(r_inter.statut, 'valide')

        # Etape 5 : Dépôt rapport final
        r_final = self.env['iit.rapport.stage'].create({
            'titre': 'Rapport final',
            'type_rapport': 'final',
            'stage_id': stage.id,
            'note': 17.0,
        })
        r_final.valider()
        self.assertEqual(r_final.statut, 'valide')

        # Etape 6 : Clôture du stage
        stage.terminer()
        stage.write({'note_finale': 17.0})
        stage.valider()
        self.assertEqual(stage.statut, 'valide')
        self.assertEqual(stage.note_finale, 17.0)

        # Vérification finale du dossier
        dossier = self.env['iit.dossier.stage'].search([
            ('stage_id', '=', stage.id),
        ], limit=1)
        self.assertTrue(dossier, "Le dossier doit toujours exister à la fin du flux.")


@tagged('iit', 'uat', 'notification')
class TestFluxNotification(IitBaseTestCase):
    """Tests UAT pour le système de notifications."""

    def test_notification_creee_et_lue(self):
        """
        Scénario : une notification est créée pour un utilisateur, puis marquée comme lue.
        """
        user = self.env.ref('base.user_admin')
        notif = self.env['iit.notification'].create({
            'titre': 'Votre rapport a été validé',
            'message': 'Votre rapport intermédiaire a été validé par votre encadreur.',
            'destinataire_id': user.id,
            'type_notification': 'succes',
        })
        self.assertFalse(notif.est_lue)
        notif.marquer_lue()
        self.assertTrue(notif.est_lue)
        self.assertTrue(notif.date_lecture)

    def test_plusieurs_notifications_independantes(self):
        """
        Marquer une notification comme lue ne modifie pas les autres.
        """
        user = self.env.ref('base.user_admin')
        notif1 = self.env['iit.notification'].create({
            'titre': 'Notification 1',
            'message': 'Message 1',
            'destinataire_id': user.id,
        })
        notif2 = self.env['iit.notification'].create({
            'titre': 'Notification 2',
            'message': 'Message 2',
            'destinataire_id': user.id,
        })
        notif1.marquer_lue()
        self.assertTrue(notif1.est_lue)
        self.assertFalse(notif2.est_lue)


@tagged('iit', 'uat', 'evaluation')
class TestFluxEvaluation(IitBaseTestCase):
    """Tests UAT pour le flux d'évaluation de stage par l'encadreur entreprise."""

    def test_encadreur_soumet_evaluation(self):
        """
        Scénario : l'encadreur entreprise remplit et soumet une évaluation portail.
        Résultat : note calculée correcte, statut 'soumise'.
        """
        stage = self._creer_stage()
        evaluation = self.env['iit.evaluation'].create({
            'type_evaluation': 'professionnelle',
            'stage_id': stage.id,
            'evaluateur_encadreur_id': self.encadreur.id,
            'note_outils': 4,
            'note_qualite': 5,
            'note_autonomie': 4,
            'note_resolution': 3,
            'note_ponctualite': 5,
            'note_delais': 4,
            'note_integration': 5,
            'note_communication': 4,
            'appreciation_texte': 'Excellent stagiaire, très investi.',
            'recommandation': 'favorable',
        })
        evaluation.statut = 'soumise'

        self.assertEqual(evaluation.statut, 'soumise')
        # Moyenne des 8 critères = (4+5+4+3+5+4+5+4)/8 = 4.25 → note_calculee = 4.25 * 4 = 17.0
        self.assertAlmostEqual(evaluation.note_calculee, 17.0, places=1)
        self.assertEqual(evaluation.evaluateur_encadreur_id, self.encadreur)
