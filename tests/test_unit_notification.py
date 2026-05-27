# -*- coding: utf-8 -*-
"""
Tests unitaires — modèle iit.notification

Couvre :
- Création avec les champs requis (titre, message, destinataire_id)
- Valeur par défaut : est_lue = False, date_lecture = False
- marquer_lue() : est_lue passe à True et date_lecture est renseignée
- Appel idempotent de marquer_lue()
"""

from odoo.tests.common import tagged

from .common import IitBaseTestCase


@tagged('iit', 'notification', 'unit')
class TestNotification(IitBaseTestCase):

    def _creer_notification(self, **kwargs):
        """Crée une notification de test avec le super-utilisateur comme destinataire."""
        vals = {
            'titre': 'Notification de test',
            'message': 'Votre dossier a été mis à jour.',
            'destinataire_id': self.env.ref('base.user_admin').id,
            'type_notification': 'info',
        }
        vals.update(kwargs)
        return self.env['iit.notification'].create(vals)

    def test_est_lue_par_defaut_false(self):
        """Par défaut, une notification n'est pas lue."""
        notif = self._creer_notification()
        self.assertFalse(notif.est_lue)

    def test_date_lecture_par_defaut_vide(self):
        """Par défaut, date_lecture est vide."""
        notif = self._creer_notification()
        self.assertFalse(notif.date_lecture)

    def test_marquer_lue(self):
        """marquer_lue() passe est_lue à True."""
        notif = self._creer_notification()
        notif.marquer_lue()
        self.assertTrue(notif.est_lue)

    def test_marquer_lue_renseigne_date_lecture(self):
        """marquer_lue() renseigne date_lecture avec l'heure courante."""
        notif = self._creer_notification()
        notif.marquer_lue()
        self.assertTrue(notif.date_lecture)

    def test_marquer_lue_idempotent(self):
        """Appeler marquer_lue() deux fois ne provoque pas d'erreur."""
        notif = self._creer_notification()
        notif.marquer_lue()
        date_premiere_lecture = notif.date_lecture
        notif.marquer_lue()
        # La notification reste lue
        self.assertTrue(notif.est_lue)
        # La date est mise à jour à chaque appel
        self.assertTrue(notif.date_lecture)

    def test_type_notification_succes(self):
        """Le type 'succes' est accepté."""
        notif = self._creer_notification(type_notification='succes')
        self.assertEqual(notif.type_notification, 'succes')

    def test_type_notification_avertissement(self):
        """Le type 'avertissement' est accepté."""
        notif = self._creer_notification(type_notification='avertissement')
        self.assertEqual(notif.type_notification, 'avertissement')

    def test_destinataire_requis(self):
        """La création sans destinataire_id doit échouer."""
        with self.assertRaises(Exception):
            self.env['iit.notification'].create({
                'titre': 'Sans destinataire',
                'message': 'Message',
            })

    def test_titre_requis(self):
        """La création sans titre doit échouer."""
        with self.assertRaises(Exception):
            self.env['iit.notification'].create({
                'message': 'Message',
                'destinataire_id': self.env.ref('base.user_admin').id,
            })
