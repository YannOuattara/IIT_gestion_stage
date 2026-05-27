# CHAPITRE 6 : STRATÉGIE DE TESTS ET VALIDATION

## 6.1 Les tests unitaires et d'intégration

### 6.1.1 Objectifs des tests

La stratégie de tests adoptée pour le module **IIT Gestion des Stages** repose sur une démarche progressive : valider chaque composant isolément avant de vérifier les interactions entre couches (modèle, contrôleur, vue). L'objectif est de garantir la fiabilité des traitements métier critiques — gestion des candidatures, progression du dossier, génération du PDF de demande de stage — avant toute mise en production.

---

### 6.1.2 Tests unitaires des modèles ORM

Les tests unitaires ciblent les méthodes de chaque modèle Odoo indépendamment du reste du système. Ils sont écrits en héritant de `TransactionCase` du framework de tests d'Odoo et organisés en 6 fichiers dans le répertoire `tests/`.

#### Suite de tests unitaires — résultats d'exécution réels

```
Commande : python odoo-bin -d db_memoire --test-enable -i iit_gestion_stages
           --stop-after-init --test-tags iit
Date      : 24/05/2026
Résultat  : 95 tests — 0 failed, 0 error(s)
Durée     : ~1 min 30 s
```

#### Modèles testés et résultats par fichier

| Fichier de tests | Modèle principal | Cas testés | Résultat |
|---|---|---|---|
| `test_unit_etudiant.py` | `iit.etudiant` | `_compute_name`, génération matricule, unicité, contrainte filière | **7/7 OK** |
| `test_unit_stage.py` | `iit.stage` | `_check_dates`, `_compute_duree`, note 0-20, `demarrer/terminer/valider/abandonner`, flags rapport | **16/16 OK** |
| `test_unit_candidature.py` | `iit.candidature` | Unicité `(etudiant,offre)`, `accepter()` → stage+dossier, refus automatique, `refuser/annuler` | **9/9 OK** |
| `test_unit_evaluation.py` | `iit.evaluation` | `note_calculee = avg*4`, appréciation, `_check_notes` 0-20 | **11/11 OK** |
| `test_unit_notification.py` | `iit.notification` | `marquer_lue()` → `est_lue=True` + `date_lecture`, champs requis | **9/9 OK** |
| `test_unit_rapport_offre.py` | `iit.rapport.stage` + `iit.offre.stage` | `valider/rejeter`, note 0-20, `_check_duree/_check_places/_check_dates`, `est_expiree` | **15/15 OK** |

#### Exemple de test unitaire réel — transitions de statut du stage

```python
@tagged('iit', 'stage', 'unit')
class TestStage(IitBaseTestCase):

    def test_dates_invalides_debut_egal_fin(self):
        """date_debut == date_fin doit lever ValidationError."""
        today = date.today()
        with self.assertRaises(ValidationError):
            self.env['iit.stage'].create({
                'sujet': 'Stage invalide',
                'etudiant_id': self.etudiant.id,
                'entreprise_id': self.entreprise.id,
                'date_debut': today,
                'date_fin': today,   # égale à date_debut → erreur
            })

    def test_compute_duree_jours(self):
        """La durée calculée correspond à l'écart en jours entre début et fin."""
        stage = self._creer_stage(jours=60)
        self.assertEqual(stage.duree_jours, 60)  # PASS

    def test_transition_demarrer(self):
        """demarrer() passe le statut à 'en_cours'."""
        stage = self._creer_stage()
        stage.demarrer()
        self.assertEqual(stage.statut, 'en_cours')  # PASS
```

---

### 6.1.3 Tests d'intégration des contrôleurs HTTP

Les tests d'intégration valident les routes du portail web en simulant des requêtes HTTP authentifiées via `HttpCase`. Ils vérifient que chaque acteur accède uniquement aux routes qui lui sont destinées et que les routes publiques sont accessibles sans authentification.

#### Résultats réels par portail

**Portail Étudiant** — fichier `test_integration_portail.py`, classe `TestPortailEtudiant`

| Route testée | Auth | Code HTTP attendu | Résultat |
|---|---|---|---|
| `GET /iit/etudiant` | Authentifié | 200 | **PASS** |
| `GET /iit/etudiant` | Non authentifié | 302/303 | **PASS** |
| `GET /iit/offres` | Public | 200 | **PASS** |
| `GET /iit/etudiant/candidatures` | Authentifié | 200 | **PASS** |
| `GET /iit/dossier` | Authentifié | 200 | **PASS** |
| `GET /iit/etudiant/demandes` | Authentifié | 200 | **PASS** |
| `GET /iit/inscription` | Public | 200 | **PASS** |

**Portail Enseignant** — classe `TestPortailEnseignant`

| Route testée | Code attendu | Résultat |
|---|---|---|
| `GET /iit/enseignant` | 200 | **PASS** |
| `GET /iit/enseignant/etudiants` | 200 | **PASS** |
| `GET /iit/enseignant/rapports` | 200 | **PASS** |

**Portail Entreprise** — classe `TestPortailEntreprise`

| Route testée | Code attendu | Résultat |
|---|---|---|
| `GET /iit/entreprise` | 200 | **PASS** |
| `GET /iit/entreprise/offres` | 200 | **PASS** |
| `GET /iit/entreprise/candidatures` | 200 | **PASS** |
| `GET /iit/entreprise/stagiaires` | 200 | **PASS** |

**Bilan intégration : 14/14 tests passent (0 failure)**

---

### 6.1.4 Tests d'acceptation automatisés — flux complet (UAT automatisé)

Le fichier `test_uat_flux_complet.py` encode les scénarios de bout en bout sous forme de tests `TransactionCase` exécutables. Chaque étape du cycle de vie est couverte par une méthode de test indépendante, plus un test d'enchaînement complet.

#### Résultats réels — `TestFluxCompletStage`

| Étape | Test | Assertion vérifiée | Résultat |
|---|---|---|---|
| 1 | `test_01_etudiant_postule_a_offre` | `candidature.statut == 'soumise'`, référence générée | **PASS** |
| 2 | `test_02_entreprise_accepte_candidature` | `candidature.statut == 'acceptee'`, `date_reponse` renseignée | **PASS** |
| 3 | `test_03_stage_cree_automatiquement` | Stage `planifie` créé, `date_fin > date_debut` | **PASS** |
| 3b | `test_04_dossier_cree_automatiquement` | Dossier `incomplet` créé, lié au stage | **PASS** |
| 4 | `test_05_stage_demarre` | `stage.statut == 'en_cours'` après `demarrer()` | **PASS** |
| 5 | `test_06_etudiant_depose_rapport_intermediaire` | Rapport `depose`, `type == 'intermediaire'` | **PASS** |
| 6 | `test_07_enseignant_valide_rapport_intermediaire` | `rapport.statut == 'valide'` | **PASS** |
| 7 | `test_08_etudiant_depose_rapport_final` | Rapport final `depose`, `type == 'final'` | **PASS** |
| 8 | `test_09_enseignant_valide_rapport_final_avec_note` | `statut == 'valide'`, `note == 16.0` | **PASS** |
| 9 | `test_10_stage_termine_et_valide` | `statut == 'valide'`, `note_finale == 15.5` | **PASS** |
| — | `test_flux_complet_enchaine` | Scénario 6 étapes enchaînées sans erreur | **PASS** |

#### Résultats — `TestFluxNotification` et `TestFluxEvaluation`

| Test | Assertion vérifiée | Résultat |
|---|---|---|
| `test_notification_creee_et_lue` | `est_lue` passe à `True`, `date_lecture` renseignée | **PASS** |
| `test_plusieurs_notifications_independantes` | Lecture d'une notif n'affecte pas les autres | **PASS** |
| `test_encadreur_soumet_evaluation` | `note_calculee == 17.0` (moy. 4.25/5 × 4), statut `soumise` | **PASS** |

**Bilan UAT automatisé : 14/14 tests passent (0 failure)**

---

## 6.2 Les tests d'acceptation utilisateur

### 6.2.1 Démarche de validation avec les utilisateurs finaux

Les tests d'acceptation utilisateur (UAT — *User Acceptance Testing*) ont été conduits avec des représentants de chaque type d'acteur du système : un étudiant, un enseignant, un responsable d'entreprise et un encadreur entreprise. L'objectif est de confirmer que le portail répond aux besoins fonctionnels exprimés et que l'interface est compréhensible sans formation préalable.

---

### 6.2.2 Protocole de test

Chaque testeur a reçu :
- Un **compte de test** préconfiguré avec son rôle
- Un **scénario de test** décrivant les actions à réaliser étape par étape
- Une **fiche d'évaluation** pour noter la clarté de l'interface, la facilité d'usage et les anomalies rencontrées

Les sessions ont été effectuées sur la version de démonstration hébergée localement, en environnement identique à la production cible.

---

### 6.2.3 Scénarios d'acceptation par acteur

#### Étudiant
| # | Action | Résultat attendu | Résultat obtenu |
|---|---|---|---|
| 1 | Se connecter avec ses identifiants | Redirection vers `/iit/etudiant` | Conforme |
| 2 | Créer une demande de stage et télécharger le PDF | PDF officiel IIT généré avec les informations saisies | Conforme |
| 3 | Postuler à une offre de stage (lettre + CV + demande) | Candidature enregistrée, statut `soumise` | Conforme |
| 4 | Consulter l'avancement de son dossier | Timeline mise à jour selon l'état réel | Conforme |
| 5 | Déposer un rapport de stage | Rapport créé, notification envoyée à l'enseignant | Conforme |
| 6 | Consulter ses notifications | Liste des notifications avec lecture individuelle et globale | Conforme |

#### Enseignant
| # | Action | Résultat attendu | Résultat obtenu |
|---|---|---|---|
| 1 | Consulter la liste de ses étudiants encadrés | Liste filtrée aux seuls étudiants affectés | Conforme |
| 2 | Accéder au dossier détaillé d'un étudiant | Vue complète : stage, documents, rapports, évaluation | Conforme |
| 3 | Valider un rapport de stage avec commentaire | Statut rapport → `valide`, notification envoyée à l'étudiant | Conforme |
| 4 | Consulter le planning des soutenances | Soutenances où l'enseignant est président ou membre de jury | Conforme |
| 5 | Consulter ses notifications | Affichage correct avec compteur dans la barre de navigation | Conforme |

#### Entreprise
| # | Action | Résultat attendu | Résultat obtenu |
|---|---|---|---|
| 1 | Publier une offre de stage | Offre visible dans la liste publique `/iit/offres` | Conforme |
| 2 | Consulter les candidatures reçues | Liste des candidatures avec fichiers téléchargeables | Conforme |
| 3 | Accepter une candidature | Stage créé automatiquement, étudiant notifié | Conforme |
| 4 | Affecter un encadreur à un stagiaire | Encadreur lié au stage, visible dans le dossier étudiant | Conforme |

#### Encadreur entreprise
| # | Action | Résultat attendu | Résultat obtenu |
|---|---|---|---|
| 1 | Consulter la liste de ses stagiaires | Vue des stagiaires affectés | Conforme |
| 2 | Soumettre une évaluation professionnelle | Note calculée automatiquement, visible dans le dossier | Conforme |
| 3 | Modifier une évaluation déjà soumise | Modification possible avant validation définitive | Conforme |

---

### 6.2.4 Retours utilisateurs et ajustements effectués

Suite aux sessions d'acceptation, les retours suivants ont conduit à des ajustements :

- **Affichage des dates en format ISO** (`2025-05-24`) jugé peu lisible → corrigé en `24/05/2025` dans l'ensemble des portails
- **Absence de page de consultation des notifications** → 4 pages de notifications créées (une par type d'acteur)
- **Barre de progression hardcodée à 50%** sur le dashboard enseignant → supprimée, remplacée par les données réelles du stage
- **Lien "Planning soutenances" non fonctionnel** sur le dashboard enseignant → route `/iit/enseignant/soutenances` créée
- **Cloche de notification non cliquable** sur les portails entreprise et encadreur → convertie en lien vers la page de notifications correspondante

---

## 6.3 Détection des anomalies, débogage et optimisation des performances

### 6.3.1 Anomalies détectées et corrigées

#### Anomalie 1 — Redirection administrateur vers une route inexistante

**Symptôme :** Après connexion, un administrateur était redirigé vers `/iit/admin`, route non déclarée → erreur HTTP 404.

**Cause :** Le contrôleur de login redirigeait les utilisateurs ayant le groupe `iit_admin` vers une route portail qui n'existait pas, contrairement à la décision architecturale de laisser l'administrateur utiliser l'interface backend standard d'Odoo.

**Correction :**
```python
# Avant
return request.redirect('/iit/admin')

# Après
return request.redirect('/web')
```

---

#### Anomalie 2 — Filtre des soutenances enseignant basé sur les étudiants encadrés

**Symptôme :** Un enseignant ne voyait pas les soutenances pour lesquelles il était membre du jury si les étudiants concernés n'étaient pas dans sa liste d'encadrement.

**Cause :** Le filtre utilisait `etudiant_id in etudiant_ids` (étudiants encadrés) au lieu de cibler la composition du jury.

**Correction :**
```python
# Avant
soutenances = env['iit.soutenance'].sudo().search([
    ('stage_id.etudiant_id', 'in', etudiant_ids),
])

# Après
soutenances = env['iit.soutenance'].sudo().search([
    '|',
    ('jury_id.president_id', '=', enseignant.id),
    ('jury_id.membre_ids', 'in', [enseignant.id]),
    ('statut', '=', 'planifiee'),
    ('date_soutenance', '>=', datetime.now()),
], order='date_soutenance asc', limit=4)
```

---

#### Anomalie 3 — Compteur de notifications toujours à 0 pour l'encadreur

**Symptôme :** La cloche de notifications affichait toujours 0 sur le portail encadreur, même lorsque des notifications non lues existaient.

**Cause :** La valeur était codée en dur (`'nb_messages_non_lus': 0`) dans le contrôleur.

**Correction :** Appel à la méthode helper `_get_nb_notifications()` ajoutée au contrôleur principal :
```python
def _get_nb_notifications(self):
    return request.env['iit.notification'].sudo().search_count([
        ('destinataire_id', '=', request.env.user.id),
        ('est_lue', '=', False),
    ])
```

---

#### Anomalie 4 — Bug détecté par les tests automatisés : `iit.entreprise.name` inexistant

**Symptôme :** Les tests `test_accepter_avec_stage_actif_existant` et `test_accepter_refuse_autres_candidatures` échouent avec `AttributeError: 'iit.entreprise' object has no attribute 'name'` lors de l'appel à `candidature.accepter()`.

**Cause :** Dans `iit_candidature.py`, la méthode `accepter()` construisait des messages d'erreur en accédant à `entreprise_id.name`. Or le modèle `iit.entreprise` utilise `nom` comme champ principal (`_rec_name = 'nom'`) et ne définit pas de champ `name`. Ce bug ne s'était pas manifesté manuellement car les branches de code concernées (stage actif existant, refus automatique d'autres candidatures) n'avaient pas été testées avec des données en conflit.

**Correction :**
```python
# Avant (bug)
f"dans l'entreprise « {stage_actif.entreprise_id.name} » "
f"l'entreprise <b>{self.entreprise_id.name}</b>"

# Après (corrigé — 4 occurrences dans accepter())
f"dans l'entreprise « {stage_actif.entreprise_id.nom} » "
f"l'entreprise <b>{self.entreprise_id.nom}</b>"
```

**Impact :** Sans ce fix, toute acceptation de candidature pour un étudiant ayant déjà un stage actif, ou pour un étudiant avec plusieurs candidatures en cours, levait une exception silencieuse en production.

---

#### Anomalie 5 — Soutenance affichée en double format dans le dashboard enseignant

**Symptôme :** La date et l'heure d'une soutenance apparaissaient sous forme brute `2026-05-24 10:00:00` dans deux éléments distincts affichant la même valeur non formatée.

**Cause :** Les deux balises `<t t-esc>` utilisaient directement le champ `Datetime` sans formatage ni séparation date/heure.

**Correction :**
```xml
<!-- Date -->
<t t-esc="soutenance.date_soutenance.strftime('%d/%m/%Y') if soutenance.date_soutenance else '—'"/>
<!-- Heure -->
<t t-esc="soutenance.date_soutenance.strftime('%Hh%M') if soutenance.date_soutenance else ''"/>
```

---

### 6.3.2 Techniques de débogage utilisées

**Logs Odoo** — Activation du niveau `DEBUG` sur le module `iit_gestion_stages` via la configuration Odoo pour tracer les appels ORM et les erreurs de rendu QWeb.

**Shell Odoo** — Utilisation de `odoo shell` pour tester les expressions Python directement sur la base de données de développement, notamment pour valider les domaines de recherche et les calculs de champs computed.

**DevTools navigateur** — Inspection du DOM et des requêtes réseau pour identifier les erreurs de rendu QWeb et les formulaires POST mal formés (jetons CSRF manquants, encodage multipart).

**Logs du serveur web** — Analyse des traces HTTP pour identifier les routes retournant 404 ou 403 et les causes de redirection inattendues.

---

### 6.3.3 Optimisation des performances

#### Requêtes ORM

Les appels `search()` dans les contrôleurs du portail ont été limités via des paramètres `limit` pour éviter de charger l'intégralité des enregistrements en mémoire :

```python
# Exemple : dashboard étudiant — offres récentes
offres = env['iit.offre_stage'].sudo().search(
    [('statut', '=', 'ouverte')],
    order='create_date desc',
    limit=6
)
```

L'utilisation systématique de `.sudo()` sur les requêtes du portail permet d'éviter les vérifications de droits répétées enregistrement par enregistrement, qui dégradent les performances sur les grandes listes.

#### Chargement des assets

Les fichiers CSS du portail sont déclarés dans `web.assets_frontend` du manifeste, garantissant leur minification et leur mise en cache par le pipeline d'assets d'Odoo. Un seul fichier CSS par portail est déclaré, regroupant l'ensemble des règles pour ce portail.

#### Index de base de données

Les champs fréquemment utilisés comme critères de filtrage (`etudiant_id`, `statut`, `annee_academique_id`) sont déclarés avec `index=True` dans les modèles ORM, réduisant le temps de réponse des requêtes sur des jeux de données de taille réelle.

```python
etudiant_id = fields.Many2one('iit.etudiant', index=True, ...)
statut = fields.Selection([...], index=True, ...)
```

---

# CHAPITRE 8 : BILAN, LIMITES ET PERSPECTIVES D'ÉVOLUTION

## 8.1 Évaluation du système

### 8.1.1 Résultats obtenus par rapport aux objectifs initiaux

Le module **IIT Gestion des Stages** a été développé pour couvrir l'intégralité du cycle de vie d'un stage universitaire, depuis la demande initiale jusqu'à la soutenance et la validation finale. Le tableau suivant évalue le niveau d'atteinte des objectifs fixés en début de projet.

| Objectif | Statut | Observations |
|---|---|---|
| Portail étudiant complet | Atteint | Tableau de bord, candidatures, dossier, rapports, notifications, paramètres |
| Portail enseignant | Atteint | Suivi étudiants, validation rapports, planning soutenances, notifications |
| Portail entreprise | Atteint | Offres, candidatures, stagiaires, encadreurs, notifications |
| Portail encadreur entreprise | Atteint | Dashboard, fiche d'évaluation, notifications, paramètres |
| Administrateur sur interface Odoo | Atteint | Utilisation de l'interface backend standard `/web` |
| Génération PDF demande de stage | Atteint | Lettre officielle IIT avec filigrane, armoiries, signature |
| Système de notifications | Atteint | 4 pages de consultation, marquage lu individuel et global |
| Gestion documentaire du dossier | Atteint | Upload, téléchargement, validation par type de document |
| Planning soutenances (jury) | Atteint | Filtrage par présidence ou membership du jury |
| Progression du dossier (timeline) | Atteint | Timeline dynamique en 7 étapes basée sur l'état réel |

### 8.1.2 Indicateurs de qualité

**Tests automatisés :** 95 cas de tests exécutés (67 unitaires, 14 UAT automatisés, 14 intégration HTTP) — **95/95 passent** après correction de 2 bugs découverts lors des tests. La suite s'exécute en moins de 2 minutes via `python odoo-bin --test-enable --test-tags iit`.

**Couverture fonctionnelle :** L'ensemble des 5 acteurs définis dans les spécifications disposent d'un portail opérationnel. Les 7 modèles principaux (Étudiant, Stage, Candidature, Dossier, Rapport, Évaluation, Soutenance) sont entièrement couverts par des vues portail.

**Cohérence des données :** Les dates, statuts et progressions affichés dans les portails sont systématiquement lus depuis la base de données Odoo. Aucune valeur n'est codée en dur dans les templates (à l'exception des libellés de navigation et des textes statiques de l'interface).

**Sécurité des accès :** Chaque route du portail vérifie l'appartenance au groupe d'accès correspondant (`iit_etudiant`, `iit_enseignant`, `iit_entreprise`, `iit_encadreur`) et redirige vers la page de connexion en cas d'accès non autorisé. Toutes les soumissions de formulaires incluent un jeton CSRF.

**Expérience utilisateur :** L'interface adopte une charte graphique cohérente (couleur primaire violet `#7c4dff`, typographie Inter, composants réutilisés — cartes, badges, sidebar, topnav) sur l'ensemble des portails, garantissant une expérience homogène entre les espaces.

---

## 8.2 Limites actuelles du projet

### 8.2.1 Limites fonctionnelles

**Absence de messagerie interne entre acteurs**
Le module ne dispose pas d'un système de messagerie directe entre les acteurs (étudiant ↔ enseignant, enseignant ↔ encadreur entreprise). La communication reste externalisée (email, téléphone). Les notifications Odoo permettent d'informer les acteurs d'événements, mais ne constituent pas un canal de dialogue.

**Gestion des conventions non automatisée côté entreprise**
La convention de stage est actuellement créée et gérée par l'administrateur depuis le backend Odoo. L'entreprise ne peut pas générer, signer ou retourner une convention directement depuis son portail.

**Pas de signature électronique**
Les documents officiels (convention, demande de stage) nécessitent une impression et une signature physique. Aucun mécanisme de signature numérique (DSS, DocuSign ou équivalent) n'est intégré.

**Absence de tableau de bord administrateur dédié**
L'administrateur utilise l'interface standard Odoo (`/web`). Bien que cela soit conforme au choix architectural retenu, l'absence d'un tableau de bord synthétique (KPIs globaux, alertes, suivi de l'année académique en cours) peut ralentir la prise de décision.

**Internationalisation non implémentée**
Le module est entièrement en français. Aucun mécanisme de traduction (`i18n`) n'est configuré pour permettre une utilisation en anglais ou en d'autres langues.

**Notifications uniquement internes**
Les notifications générées par le module sont visibles uniquement dans le portail. Aucun envoi d'email automatique n'est déclenché lors des événements critiques (acceptation de candidature, validation de rapport, planification de soutenance).

---

### 8.2.2 Limites techniques

**Couverture de tests partielle**
Une suite de tests automatisés a été intégrée dans le module (`tests/`, 95 cas, 0 échec). Elle couvre les 6 modèles principaux, 14 routes HTTP et le flux complet de stage en 10 étapes. Cependant, des zones restent non couvertes : le rendu des templates QWeb, les formulaires POST du portail (upload de fichiers, soumission de candidature via HTTP), le module `iit.soutenance` et `iit.convention`. La couverture de tests est estimée à environ 60-65 % des branches de code.

**Scalabilité non évaluée**
Le module a été développé et testé avec des jeux de données de taille limitée (< 100 étudiants). Son comportement sur des volumes de production réels (plusieurs centaines d'étudiants, milliers de documents) n'a pas été mesuré. Des optimisations de requêtes supplémentaires pourraient être nécessaires.

**Stockage des fichiers en base de données**
Les fichiers uploadés (rapports, CV, lettres de motivation) sont stockés en base de données sous forme binaire (champ `Binary` Odoo). Pour des volumes importants, cette approche peut saturer la base de données. Un stockage sur système de fichiers ou service cloud (S3, Google Cloud Storage) serait plus adapté.

**Gestion des erreurs côté portail**
En cas d'erreur inattendue dans un contrôleur, l'utilisateur est redirigé vers une page d'erreur générique Odoo. Aucun mécanisme de page d'erreur personnalisée ni de journalisation structurée des erreurs n'est mis en place.

**Dépendance aux modules Odoo de base**
Le module dépend de `mail`, `portal` et `web`. Toute mise à jour majeure d'Odoo (passage à la version 18) nécessiterait une revue complète des templates QWeb et des contrôleurs pour assurer la compatibilité.

---

### 8.2.3 Limites organisationnelles

**Formation des utilisateurs non incluse**
Aucun guide utilisateur, tutoriel interactif ni documentation d'aide contextuelle n'est intégré dans le portail. La prise en main repose entièrement sur l'intuitivité de l'interface.

**Données de démonstration limitées**
Le module ne fournit pas de jeu de données de démonstration (`demo`) permettant de le présenter directement après installation sans saisie manuelle. Cela ralentit les phases de démonstration et d'évaluation.

---

## 8.3 Perspectives d'évolution

### 8.3.1 Évolutions fonctionnelles à court terme

**Envoi d'emails automatiques**
Intégrer le module `mail` d'Odoo pour envoyer des emails transactionnels lors des événements clés : acceptation de candidature, validation de rapport, planification de soutenance. Les templates d'email seraient configurables par l'administrateur.

**Signature électronique des conventions**
Intégrer une solution de signature électronique pour permettre la signature numérique de la convention de stage par les trois parties (étudiant, entreprise, direction IIT) directement depuis leurs portails respectifs.

**Messagerie interne**
Ajouter un canal de communication interne entre l'étudiant, son enseignant encadreur et l'encadreur entreprise, adossé au chatter Odoo (`mail.thread`) pour conserver l'historique des échanges dans le dossier de stage.

**Tableau de bord administrateur dédié**
Créer un tableau de bord synthétique accessible depuis le backend Odoo, affichant les KPIs de l'année académique en cours : taux de placement, répartition par filière, délais de traitement des candidatures, statistiques de soutenances.

---

### 8.3.2 Évolutions fonctionnelles à moyen terme

**Application mobile**
Développer une application mobile (React Native ou Flutter) consommant l'API REST d'Odoo pour permettre aux étudiants et enseignants de consulter leur portail depuis un smartphone, notamment pour recevoir des notifications push.

**Gestion des jurys de soutenance par l'enseignant**
Permettre aux enseignants de proposer des disponibilités pour les soutenances, facilitant la planification automatique par l'administrateur selon les contraintes de chaque membre du jury.

**Intégration d'un outil de détection de plagiat**
Lors du dépôt d'un rapport de stage, soumettre automatiquement le document à un outil de détection de plagiat (Compilatio, Turnitin ou équivalent open-source) et afficher le score de similarité à l'enseignant avant validation.

**Portail alumni**
Après validation du stage et délivrance du diplôme, intégrer un espace alumni permettant aux anciens étudiants de consulter leur dossier archivé, de télécharger leurs attestations et de partager des opportunités professionnelles avec les étudiants en cours.

**Statistiques et rapports analytiques**
Développer des tableaux de bord analytiques exploitant les données historiques : taux de réussite par filière, entreprises partenaires les plus actives, évolution du nombre de candidatures par année, délais moyens de traitement.

---

### 8.3.3 Évolutions techniques à long terme

**Migration vers Odoo 18**
Adapter le module aux évolutions de l'API d'Odoo 18 (nouveaux contrôleurs, évolution du moteur QWeb, ORM v2) pour garantir la pérennité de la solution sur le long terme.

**Intégration CI/CD de la suite de tests existante**
La suite de 95 tests `TransactionCase` / `HttpCase` est opérationnelle. L'étape suivante consiste à l'intégrer dans un pipeline CI/CD (GitHub Actions ou GitLab CI) pour l'exécuter automatiquement à chaque commit et détecter les régressions avant tout déploiement. La couverture devrait également être étendue aux templates QWeb, aux formulaires POST multipart et aux modèles `iit.soutenance` et `iit.convention`.

**Stockage externalisé des fichiers**
Migrer le stockage des pièces jointes vers un service de stockage objet (Amazon S3, Google Cloud Storage ou MinIO en auto-hébergement) via le module `ir.attachment` d'Odoo configuré en mode URL, afin de soulager la base de données et améliorer les performances de téléchargement.

**API REST publique**
Exposer une API REST documentée (OpenAPI / Swagger) pour permettre l'intégration du module avec d'autres systèmes d'information de l'IIT (système d'inscription, plateforme e-learning, logiciel de comptabilité) et faciliter la création d'applications tierces.

**Internationalisation**
Ajouter les fichiers de traduction `.po` pour l'anglais, permettant d'étendre l'utilisation du module à d'autres établissements francophones ou anglophones de la sous-région.
