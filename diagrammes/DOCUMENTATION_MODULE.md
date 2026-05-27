# Documentation complète — Module `iit_gestion_stages`
### Institut Ivoirien de Technologie — Plateforme de gestion des stages

> **Version :** 17.0.1.0.0
> **Auteur :** Ouattara Yann Cédric Emmanuel
> **Licence :** LGPL-3
> **Catégorie :** Education

---

## Table des matières

1. [Présentation du module](#1-présentation-du-module)
2. [Stack technologique](#2-stack-technologique)
3. [Architecture du module](#3-architecture-du-module)
4. [Acteurs et rôles](#4-acteurs-et-rôles)
5. [Sécurité et contrôle d'accès](#5-sécurité-et-contrôle-daccès)
6. [Fonctionnalités clés](#6-fonctionnalités-clés)
7. [Guide de prise en main](#7-guide-de-prise-en-main)
8. [Administration et maintenance](#8-administration-et-maintenance)

---

## 1. Présentation du module

Le module `iit_gestion_stages` est une plateforme web complète de gestion des stages universitaires développée pour l'**Institut Ivoirien de Technologie (IIT)** de Grand-Bassam, Côte d'Ivoire.

Il couvre l'intégralité du cycle de vie d'un stage, depuis la publication d'une offre par une entreprise jusqu'à la soutenance et la validation finale par le jury. La plateforme est accessible via des portails web dédiés à chaque type d'acteur, sans interface backend exposée aux utilisateurs finaux.

### Périmètre fonctionnel

| Domaine | Fonctionnalités couvertes |
|---------|--------------------------|
| Offres et candidatures | Publication, postulation, lettre de motivation, CV, demande de stage IIT |
| Suivi pédagogique | Dossier de stage, documents, convention, rapports |
| Encadrement | Affectation encadreur académique et encadreur entreprise |
| Évaluation | Fiche d'évaluation entreprise + note académique enseignant |
| Soutenance | Planification, jury, délibération, note finale |
| Administration | Comptes utilisateurs, années académiques, archivage |
| Traçabilité | Journal d'audit, notifications, séquences automatiques |

---

## 2. Stack technologique

### Backend

| Technologie | Rôle | Version |
|-------------|------|---------|
| **Odoo** | Framework applicatif (ORM, routing, vues, sécurité) | 17.0 |
| **Python** | Langage serveur, logique métier, contrôleurs | 3.10+ |
| **PostgreSQL** | Base de données relationnelle | 14+ |

### Frontend (portails web)

| Technologie | Rôle |
|-------------|------|
| **QWeb** | Moteur de templates Odoo (XML + expressions Python inline) |
| **HTML5 / CSS3** | Structure et mise en forme des portails |
| **JavaScript (vanilla)** | Interactions légères (dropdowns, upload préview) |
| **Inter (Google Fonts)** | Typographie des portails |

### Modules Odoo requis (dépendances)

| Module | Rôle |
|--------|------|
| `base` | Modèles fondamentaux Odoo (res.users, res.partner) |
| `mail` | Fil de discussion, tracking des champs, activités |
| `web` | Interface backend Odoo, assets JS/CSS |
| `portal` | Authentification portail, session utilisateur web |

### Structure des fichiers

```
iit_gestion_stages/
├── __manifest__.py          # Déclaration du module
├── __init__.py
├── controllers/
│   └── main.py              # Tous les contrôleurs HTTP (routes portails)
├── models/
│   ├── iit_annee_academique.py
│   ├── iit_candidature.py
│   ├── iit_convention.py
│   ├── iit_demande_stage.py
│   ├── iit_document.py
│   ├── iit_dossier_stage.py
│   ├── iit_encadreur_entreprise.py
│   ├── iit_enseignant.py
│   ├── iit_entreprise.py
│   ├── iit_etudiant.py
│   ├── iit_evaluation.py
│   ├── iit_filiere.py
│   ├── iit_journal_audit.py
│   ├── iit_jury.py
│   ├── iit_notification.py
│   ├── iit_offre_stage.py
│   ├── iit_rapport_stage.py
│   ├── iit_stage.py
│   ├── iit_soutenance.py
│   └── iit_universite.py
├── security/
│   ├── iit_security.xml     # Groupes de sécurité
│   └── ir.model.access.csv  # Droits d'accès aux modèles
├── data/
│   └── iit_sequences_data.xml  # Séquences de référencement automatique
├── views/
│   ├── portal_*.xml         # Templates des portails web
│   ├── iit_*_views.xml      # Vues backend Odoo
│   └── report_*.xml         # Rapports PDF (demande de stage)
├── static/src/
│   ├── css/                 # Feuilles de style par portail
│   └── js/                  # Scripts JavaScript
└── wizard/                  # Assistants (affectation, archivage, etc.)
```

### Séquences de référencement automatique

| Objet | Préfixe | Exemple |
|-------|---------|---------|
| Candidature | `CAND/AAAA/` | CAND/2026/0001 |
| Stage | `STG/AAAA/` | STG/2026/0012 |
| Demande de stage | `DEM/AAAA/` | DEM/2026/0003 |
| Filière | `FIL/` | FIL/0001 |

---

## 3. Architecture du module

### Modèles de données et relations

```
iit.universite
    └── iit.filiere (One2many)
            └── iit.etudiant (Many2one)

iit.etudiant ──────────────────────────────────────────────┐
    ├── iit.demande.stage (One2many)                        │
    ├── iit.candidature (One2many)                          │
    └── iit.stage (One2many)                                │
            ├── iit.convention                              │
            ├── iit.dossier.stage                           │
            │       └── iit.document (One2many)             │
            ├── iit.rapport.stage (One2many)                │
            ├── iit.evaluation (One2many)                   │
            └── iit.soutenance (Many2one)                   │
                    └── iit.jury                            │

iit.entreprise                                             │
    ├── iit.offre.stage (One2many)                         │
    │       └── iit.candidature (One2many) ────────────────┘
    └── iit.encadreur.entreprise (One2many)

iit.enseignant
    └── iit.stage.encadreur_academique_id (Many2one)

iit.administrateur
    └── gestion via backend Odoo

iit.annee.academique
    └── iit.stage.annee_academique_id (Many2one)
```

### Cycle de vie d'un stage

```
[OFFRE publiée par entreprise]
        ↓
[CANDIDATURE soumise par étudiant]
  (lettre motivation + CV + demande de stage IIT)
        ↓
[ACCEPTATION ou REFUS par entreprise]
        ↓ (si acceptée)
[STAGE créé automatiquement]
  + Dossier de stage créé
        ↓
[CONVENTION générée, signée, validée]
        ↓
[STAGE démarre]
  → Dépôt rapport intermédiaire
  → Dépôt rapport final
  → Évaluation entreprise (encadreur entreprise)
  → Évaluation académique (enseignant)
        ↓
[SOUTENANCE planifiée par admin]
  → Jury constitué
  → Délibération → Note finale
        ↓
[STAGE validé / ajourné]
```

---

## 4. Acteurs et rôles

Le module distingue **5 rôles utilisateur**, chacun disposant de son propre portail web et de ses droits d'accès.

### 4.1 Étudiant (`group_etudiant`)

L'étudiant est le bénéficiaire central du module. Il interagit avec la plateforme depuis son inscription jusqu'à la soutenance.

**Portail :** `/iit/etudiant`

| Action | Route |
|--------|-------|
| Tableau de bord | `/iit/etudiant` |
| Voir les offres de stage | `/iit/offres` |
| Postuler à une offre | `/iit/offres/{id}/postuler` |
| Voir mes candidatures | `/iit/etudiant/candidatures` |
| Créer / modifier une demande de stage IIT | `/iit/etudiant/demandes` |
| Télécharger la demande en PDF | `/iit/etudiant/demande/{id}/pdf` |
| Suivre mon dossier de stage | `/iit/dossier` |
| Déposer un document dans le dossier | `/iit/dossier/document/uploader` |
| Déposer un rapport | `/iit/rapport/deposer` |
| Paramètres du profil | `/iit/etudiant/parametres` |

---

### 4.2 Entreprise (`group_entreprise`)

L'entreprise publie des offres, reçoit et traite les candidatures, accueille les stagiaires.

**Portail :** `/iit/entreprise`

| Action | Route |
|--------|-------|
| Tableau de bord | `/iit/entreprise` |
| Publier une offre | `/iit/entreprise/offre` |
| Liste de mes offres | `/iit/entreprise/offres` |
| Modifier / fermer / supprimer une offre | `/iit/entreprise/offre/{id}/modifier` |
| Liste des candidatures reçues | `/iit/entreprise/candidatures` |
| Détail d'une candidature (accepter/refuser) | `/iit/entreprise/candidatures/{id}` |
| Télécharger la demande de stage d'un candidat | `/iit/entreprise/candidatures/{id}/demande/download` |
| Voir les stagiaires en cours | `/iit/entreprise/stagiaires` |
| Affecter un encadreur entreprise | `/iit/entreprise/stage/{id}/affecter` |
| Gérer les encadreurs | `/iit/entreprise/encadreur/creer` |
| Paramètres du profil | `/iit/entreprise/parametres` |

---

### 4.3 Encadreur Entreprise (`group_encadreur_entreprise`)

L'encadreur entreprise est un employé désigné par l'entreprise pour encadrer un stagiaire sur le terrain.

**Portail :** `/iit/encadreur`

| Action | Route |
|--------|-------|
| Tableau de bord (stagiaires suivis) | `/iit/encadreur` |
| Valider la présence d'un stagiaire | `/iit/encadreur/stagiaire/{id}/valider-presence` |
| Remplir la fiche d'évaluation | `/iit/encadreur/evaluation/{stage_id}` |
| Soumettre l'évaluation | `/iit/encadreur/evaluation/{stage_id}/soumettre` |
| Paramètres du profil | `/iit/encadreur/parametres` |

---

### 4.4 Enseignant (`group_enseignant`)

L'enseignant est l'encadreur académique. Il suit les étudiants qui lui sont affectés, lit leurs rapports et les évalue.

**Portail :** `/iit/enseignant`

| Action | Route |
|--------|-------|
| Tableau de bord | `/iit/enseignant` |
| Liste de mes étudiants | `/iit/enseignant/etudiants` |
| Fiche détaillée d'un étudiant | `/iit/enseignant/etudiants/{id}` |
| Liste des rapports à traiter | `/iit/enseignant/rapports` |
| Lire et décider (valider/rejeter) un rapport | `/iit/enseignant/rapports/{id}` |
| Télécharger un rapport | `/iit/enseignant/rapport/{id}/download` |
| Paramètres du profil | `/iit/enseignant/parametres` |

---

### 4.5 Administrateur (`group_administrateur`)

L'administrateur gère la plateforme dans son intégralité depuis le backend Odoo (interface `/web`).

| Responsabilité |
|---------------|
| Créer / activer / désactiver les comptes utilisateurs |
| Configurer les filières, l'université, les années académiques |
| Valider les demandes de stage soumises par les étudiants |
| Affecter un encadreur académique à un étudiant |
| Planifier les soutenances et constituer les jurys |
| Consulter le journal d'audit |
| Lancer l'archivage de fin d'année |
| Exporter les données |

---

## 5. Sécurité et contrôle d'accès

### 5.1 Groupes de sécurité Odoo

Définis dans `security/iit_security.xml`, les 5 groupes sont rattachés à la catégorie **"IIT Gestion des Stages"**.

| ID technique | Nom affiché |
|-------------|-------------|
| `group_etudiant` | Etudiant |
| `group_enseignant` | Enseignant Encadreur |
| `group_administrateur` | Administrateur IIT |
| `group_encadreur_entreprise` | Encadreur Entreprise |
| `group_entreprise` | Entreprise |

### 5.2 Droits d'accès aux modèles (ACL)

Définis dans `security/ir.model.access.csv`. Tous les utilisateurs authentifiés (`base.group_user`) ont les droits CRUD complets sur tous les modèles métier. Le contrôle fin des accès est assuré au niveau du contrôleur HTTP.

```
Modèle                   | Lecture | Écriture | Création | Suppression
-------------------------|---------|----------|----------|------------
iit.etudiant             |   ✓     |    ✓     |    ✓     |     ✓
iit.entreprise           |   ✓     |    ✓     |    ✓     |     ✓
iit.stage                |   ✓     |    ✓     |    ✓     |     ✓
iit.candidature          |   ✓     |    ✓     |    ✓     |     ✓
iit.offre.stage          |   ✓     |    ✓     |    ✓     |     ✓
iit.convention           |   ✓     |    ✓     |    ✓     |     ✓
iit.demande.stage        |   ✓     |    ✓     |    ✓     |     ✓
(tous les autres modèles)|   ✓     |    ✓     |    ✓     |     ✓
```

### 5.3 Contrôle d'accès au niveau des contrôleurs

Chaque route du portail implémente une vérification d'identité via des méthodes privées :

```python
# Vérification étudiant
etudiant = self._get_etudiant()
if not etudiant:
    return request.redirect('/web/login')

# Vérification entreprise
entreprise = self._get_entreprise()
if not entreprise:
    return request.redirect('/web/login')
```

**Isolation des données** : chaque acteur ne peut accéder qu'à ses propres données. Par exemple, une entreprise ne peut voir que les candidatures liées à ses propres offres :

```python
cand = request.env['iit.candidature'].sudo().browse(cand_id)
if cand.entreprise_id.id != entreprise.id:
    return request.redirect('/iit/entreprise/candidatures')
```

### 5.4 Protection CSRF

Tous les formulaires POST incluent un token CSRF Odoo :
```xml
<input type="hidden" name="csrf_token" t-att-value="request.csrf_token()"/>
```

### 5.5 Authentification

- La connexion passe par `/web/login` (route Odoo standard).
- Un système d'inscription public (`/iit/inscription`) permet la création de comptes en attente de validation.
- Les comptes sont **activés manuellement par l'administrateur** depuis le backend.
- La déconnexion se fait via `/web/session/logout`.

### 5.6 Isolation des téléchargements de fichiers

Les routes de téléchargement vérifient systématiquement l'appartenance du document à l'acteur connecté :

```python
# Route entreprise — téléchargement demande de stage
# Vérifie que la candidature appartient bien à l'entreprise connectée
if cand.entreprise_id.id != entreprise.id:
    return request.redirect('/iit/entreprise/candidatures')
```

---

## 6. Fonctionnalités clés

### 6.1 Gestion des offres de stage

L'entreprise crée des offres avec : titre, domaine (développement web, IA, cybersécurité, etc.), description, durée (en semaines), date limite, nombre de places, profil recherché, compétences requises.

- Une offre peut être en statut **Ouverte** ou **Fermée**.
- Une offre ne peut pas être supprimée si des candidatures existent.
- Les offres ouvertes sont visibles publiquement sur `/iit/offres` (accessible sans connexion).

### 6.2 Candidature à une offre

Lors de la postulation, l'étudiant joint **3 documents** :
1. **Lettre de motivation** (PDF ou DOC, 5 Mo max)
2. **CV** (PDF, 5 Mo max)
3. **Demande de stage officielle IIT** (PDF généré via le module, 5 Mo max)

Contraintes métier :
- Un étudiant ne peut postuler qu'**une seule fois** par offre.
- Un étudiant ayant un **stage en cours** ne peut plus postuler.
- Lorsqu'une candidature est **acceptée**, toutes les autres candidatures en cours de cet étudiant sont **automatiquement refusées**.
- L'acceptation d'une candidature **crée automatiquement un stage et un dossier de stage**.

### 6.3 Demande de stage IIT

L'étudiant génère une **lettre officielle IIT** depuis son portail (`/iit/etudiant/demandes`) :
- La lettre est pré-remplie avec les informations de l'étudiant (nom, filière, niveau).
- L'étudiant renseigne uniquement : la date, le destinataire (titre, poste, nom de l'entreprise).
- Le corps de la lettre est verrouillé (contenu officiel IIT).
- La lettre peut être **téléchargée en PDF** pour être jointe à une candidature.
- Elle peut être soumise à l'administration pour validation (statuts : brouillon → soumise → validée / rejetée).

### 6.4 Dossier de stage

Chaque stage dispose d'un dossier associé avec une **timeline de progression en 7 étapes** :

| Étape | Condition de complétion |
|-------|------------------------|
| 1. Demande de stage | Document `demande_stage` déposé OU demande validée |
| 2. Convention | Document `convention` déposé OU convention signée |
| 3. Démarrage | Stage en statut `en_cours` ou supérieur |
| 4. Rapport intermédiaire | Document ou rapport intermédiaire déposé |
| 5. Rapport final | Document ou rapport final déposé |
| 6. Soutenance | Soutenance en statut `terminee` |
| 7. Résultat final | Stage en statut `valide` |

La barre de progression globale affiche le pourcentage d'avancement calculé en temps réel.

### 6.5 Convention de stage

Générée automatiquement à la création d'un stage, la convention doit être :
1. Téléchargée par l'étudiant
2. Signée par l'entreprise
3. Déposée sur la plateforme
4. Validée par l'administrateur

### 6.6 Rapports de stage

L'étudiant dépose deux types de rapports :
- **Rapport intermédiaire** : à mi-parcours
- **Rapport final** : en fin de stage, avec une date d'échéance

L'enseignant peut **valider** ou **rejeter** (avec commentaires) chaque rapport. En cas de rejet, l'étudiant corrige et redépose.

### 6.7 Évaluation du stagiaire

Deux évaluations distinctes sont réalisées :

**Encadreur entreprise** (fiche d'évaluation terrain) :
- Compétences techniques
- Compétences relationnelles
- Ponctualité et assiduité
- Respect des délais
- Comportement professionnel
- Note globale + appréciation

**Enseignant** (évaluation académique) :
- Qualité du rapport écrit
- Note finale sur 20

La note finale du stage est la synthèse des deux évaluations.

### 6.8 Soutenance

L'administrateur planifie la soutenance :
- Date, heure, salle
- Constitution du jury (président + membres enseignants)
- Délibération → note finale → statut **Admis** ou **Ajourné**

### 6.9 Journal d'audit

Toutes les actions sensibles (connexion, création de compte, archivage, validation) sont enregistrées dans `iit.journal.audit` avec l'IP, la date et l'utilisateur concerné.

### 6.10 Notifications

Le système de notifications alerte chaque acteur des événements qui le concernent (candidature acceptée, rapport rejeté, soutenance planifiée, etc.). Les notifications sont visibles dans les tableaux de bord.

---

## 7. Guide de prise en main

### 7.1 Prérequis

- Odoo 17.0 installé et fonctionnel
- Module `iit_gestion_stages` installé (`-i iit_gestion_stages`)
- Accès administrateur au backend Odoo (`/web`)

### 7.2 Mise en place initiale (Administrateur)

#### Étape 1 — Configurer l'université et les filières

1. Connectez-vous au backend : `http://[serveur]/web`
2. Aller dans **IIT Stages → Configuration → Université**
3. Créer la fiche de l'IIT (nom, adresse, ville, email)
4. Aller dans **Configuration → Filières**
5. Créer chaque filière proposée (ex : Informatique et Génie Logiciel, Réseaux et Télécoms, Finance et Comptabilité…)

#### Étape 2 — Créer l'année académique

1. Aller dans **IIT Stages → Configuration → Années académiques**
2. Créer une nouvelle année (ex : 2025-2026)
3. Cocher **Année active** pour la définir comme année en cours

#### Étape 3 — Créer les comptes utilisateurs

Pour chaque acteur (étudiant, enseignant, entreprise, encadreur entreprise) :
1. Aller dans **IIT Stages → Utilisateurs**
2. Cliquer **Nouveau**
3. Renseigner les informations (nom, email, filière pour les étudiants, etc.)
4. Attribuer le **groupe de sécurité** correspondant
5. Activer le compte (cocher **Actif**)

> **Alternative :** Les utilisateurs peuvent s'inscrire eux-mêmes via `http://[serveur]/iit/inscription`. L'administrateur doit ensuite valider le compte depuis le backend.

---

### 7.3 Utilisation — Portail Étudiant

**Accès :** `http://[serveur]/iit/etudiant`

#### Se connecter
1. Aller sur `http://[serveur]/web/login`
2. Saisir email et mot de passe
3. Être redirigé automatiquement vers le tableau de bord étudiant

#### Créer sa demande de stage officielle
1. Cliquer sur **Demandes de stage** dans le menu
2. Cliquer sur **+ Nouvelle demande de stage**
3. Renseigner la date, le destinataire (titre, poste, nom de l'entreprise)
4. Cliquer **Enregistrer la demande**
5. Cliquer **Télécharger PDF** pour obtenir la lettre au format PDF officiel IIT

#### Postuler à une offre
1. Aller dans **Offres de stage**
2. Parcourir les offres disponibles, filtrer par domaine / durée
3. Cliquer **Postuler** sur une offre
4. Téléverser :
   - La **lettre de motivation** (PDF ou DOC)
   - Le **CV** (PDF)
   - La **demande de stage IIT** (PDF téléchargé à l'étape précédente)
5. Cliquer **Soumettre ma candidature**

#### Suivre son dossier
1. Aller dans **Mon dossier**
2. Consulter la timeline de progression (7 étapes)
3. Déposer les documents requis (convention, rapports) depuis la section **Documents du dossier**
4. Suivre le statut de chaque document (À déposer → Déposé en attente → Validé)

#### Déposer un rapport
1. Aller dans **Mes rapports**
2. Sélectionner le type (Intermédiaire ou Final)
3. Téléverser le fichier PDF
4. Confirmer le dépôt

---

### 7.4 Utilisation — Portail Entreprise

**Accès :** `http://[serveur]/iit/entreprise`

#### Publier une offre de stage
1. Aller dans **Mes offres → + Nouvelle offre**
2. Renseigner : titre, domaine, description, durée (semaines), date limite, nombre de places, profil et compétences recherchés
3. Cliquer **Publier l'offre**
4. L'offre est immédiatement visible par les étudiants

#### Traiter une candidature
1. Aller dans **Candidatures**
2. Cliquer sur une candidature pour voir le **dossier complet** :
   - Profil de l'étudiant (filière, niveau, email)
   - Lettre de motivation (téléchargeable)
   - CV (téléchargeable)
   - Demande de stage IIT (téléchargeable)
3. Choisir :
   - **Accepter** → définir les dates de début et de fin du stage → cliquer **Accepter et créer le stage**
   - **Refuser** → cliquer **Refuser la candidature**

> Accepter une candidature crée automatiquement le stage et un dossier de suivi. Toutes les autres candidatures en cours de l'étudiant sont automatiquement refusées.

#### Affecter un encadreur entreprise
1. Aller dans **Stagiaires**
2. Cliquer sur un stagiaire
3. Sélectionner un encadreur dans la liste déroulante
4. Confirmer l'affectation

#### Gérer les encadreurs
1. Aller dans **Paramètres → Encadreurs**
2. Ajouter un encadreur (nom, prénom, email, poste, numéro employé)
3. Un compte utilisateur sera créé pour qu'il accède au portail encadreur

---

### 7.5 Utilisation — Portail Encadreur Entreprise

**Accès :** `http://[serveur]/iit/encadreur`

#### Remplir la fiche d'évaluation
1. Sur le tableau de bord, voir les stagiaires assignés
2. Cliquer sur un stagiaire → **Évaluer**
3. Renseigner les 5 critères :
   - Compétences techniques (note)
   - Compétences relationnelles (note)
   - Ponctualité et assiduité (note)
   - Respect des délais (note)
   - Comportement professionnel (note)
4. Saisir la note globale et une appréciation textuelle
5. Cliquer **Soumettre l'évaluation**

---

### 7.6 Utilisation — Portail Enseignant

**Accès :** `http://[serveur]/iit/enseignant`

#### Consulter ses étudiants
1. Aller dans **Mes étudiants**
2. Filtrer par filière, niveau ou statut
3. Cliquer sur un étudiant pour voir sa fiche complète (stage, dossier, rapports, évaluation)

#### Traiter un rapport
1. Aller dans **Rapports**
2. Filtrer par type (intermédiaire / final) ou statut (déposé / en attente)
3. Cliquer sur un rapport → **Télécharger** pour le lire
4. Ajouter des commentaires si nécessaire
5. Choisir :
   - **Valider** → le rapport est accepté
   - **Rejeter** → saisir un motif, l'étudiant sera notifié pour corriger et redéposer

---

### 7.7 Utilisation — Backend Administrateur

**Accès :** `http://[serveur]/web` (avec compte administrateur IIT)

#### Valider une demande de stage
1. Aller dans **IIT Stages → Demandes de stage**
2. Ouvrir une demande au statut **Soumise**
3. Vérifier les informations
4. Cliquer **Valider** ou **Rejeter** (avec motif)

#### Affecter un encadreur académique
1. Aller dans **IIT Stages → Stages**
2. Ouvrir un stage
3. Dans le champ **Encadreur académique**, sélectionner un enseignant disponible
4. Enregistrer

#### Planifier une soutenance
1. Aller dans **IIT Stages → Soutenances → + Créer**
2. Lier au stage concerné
3. Définir la date, l'heure, la salle
4. Constituer le jury (président + membres)
5. Enregistrer → les participants sont notifiés

#### Délibérer après soutenance
1. Ouvrir la soutenance
2. Cliquer **Effectuer la soutenance**
3. Saisir la note finale
4. Choisir **Admis** ou **Ajourné**
5. Le stage passe automatiquement au statut **Validé** si admis

#### Lancer l'archivage de fin d'année
1. Aller dans **Configuration → Années académiques**
2. Ouvrir l'année en cours
3. Cliquer **Archiver l'année**
4. Confirmer → tous les dossiers sont clôturés et verrouillés, les statistiques sont générées

---

## 8. Administration et maintenance

### 8.1 Mise à jour du module

Après modification du code source :
```bash
# Depuis le répertoire Odoo
python odoo-bin -u iit_gestion_stages -d [nom_base_de_données]
```

### 8.2 Sauvegarde

Sauvegarder régulièrement :
- La base de données PostgreSQL
- Le dossier `filestore` d'Odoo (contient les pièces jointes binaires : CV, rapports, demandes PDF)

```bash
# Sauvegarde base de données
pg_dump -U odoo [nom_base] > backup_$(date +%Y%m%d).sql

# Sauvegarde filestore
cp -r ~/.local/share/Odoo/filestore/[nom_base] /chemin/sauvegarde/
```

### 8.3 Vérifications périodiques recommandées

| Fréquence | Action |
|-----------|--------|
| Chaque début d'année | Créer la nouvelle année académique et la marquer active |
| Chaque semaine | Vérifier les comptes en attente d'activation |
| Chaque mois | Consulter le journal d'audit |
| Fin d'année | Lancer l'archivage via le wizard dédié |

### 8.4 Résolution des problèmes courants

| Symptôme | Cause probable | Solution |
|----------|----------------|----------|
| L'étudiant voit "Aucun stage actif" | Aucun stage lié à son compte | Vérifier la liaison `etudiant_id` dans le stage |
| La progression du dossier reste à 0% | Aucun document déposé et stage en statut `planifie` | Déposer un document dans la section Documents du dossier |
| Le bouton "Postuler" est grisé | Offre fermée ou places complètes ou stage en cours | Vérifier le statut de l'offre et l'état du stage de l'étudiant |
| L'entreprise ne voit pas ses candidatures | Mauvaise liaison `entreprise_id` | Vérifier que le compte entreprise est lié à la fiche `iit.entreprise` |
| Erreur au dépôt d'un fichier | Taille > 5 Mo ou format non accepté | Compresser le fichier ou le convertir en PDF |

---

*Documentation générée le 2026-05-23 — Institut Ivoirien de Technologie, Grand-Bassam*
