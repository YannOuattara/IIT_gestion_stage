# Rapport Technique — Module `iit_gestion_stages`
### Institut Ivoirien de Technologie — Plateforme de gestion des stages universitaires

> **Version :** 17.0.1.0.0
> **Auteur :** Ouattara Yann Cédric Emmanuel
> **Site :** [www.iit.ci](https://www.iit.ci)

---

## Table des matières

1. [Présentation de la stack technologique](#1-présentation-de-la-stack-technologique)
2. [Implémentation de la sécurité et du contrôle d'accès](#2-implémentation-de-la-sécurité-et-du-contrôle-daccès)
3. [Développement des fonctionnalités clés](#3-développement-des-fonctionnalités-clés)
4. [Guide de prise en main et transfert de compétences](#4-guide-de-prise-en-main-et-transfert-de-compétences)

---

## 1. Présentation de la stack technologique

### 1.1 Vue d'ensemble de l'architecture

Le module `iit_gestion_stages` est développé sous la forme d'un **module Odoo 17** complet. Il s'appuie sur une architecture **trois tiers** (Three-Tier Architecture) combinée au patron **MVC (Modèle - Vue - Contrôleur)** nativement fourni par le framework Odoo.

---

#### Architecture trois tiers

L'architecture trois tiers sépare strictement l'application en trois couches indépendantes qui communiquent de façon séquentielle :

```
╔══════════════════════════════════════════════════════════════════════╗
║                  COUCHE 1 — PRÉSENTATION (Tier Client)               ║
║                                                                      ║
║   Navigateur web de l'utilisateur final                              ║
║                                                                      ║
║   ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌───────────┐ ║
║   │  Étudiant   │  │  Entreprise │  │  Enseignant │  │   Admin   │ ║
║   │ /iit/etudiant│ │/iit/entreprise│ │/iit/enseignant│ │   /web   │ ║
║   └─────────────┘  └─────────────┘  └─────────────┘  └───────────┘ ║
║                                                                      ║
║   Technologies : HTML5 · CSS3 · JavaScript (vanilla) · QWeb rendu   ║
╚══════════════════════════╤═══════════════════════════════════════════╝
                           │
                           │  Protocole HTTPS
                           │  Requêtes GET (consultation)
                           │  Requêtes POST (soumission formulaires, upload)
                           │  Réponses HTML (pages rendues côté serveur)
                           │
╔══════════════════════════▼═══════════════════════════════════════════╗
║               COUCHE 2 — LOGIQUE MÉTIER (Tier Application)           ║
║                                                                      ║
║                      Serveur Odoo 17 (Python)                        ║
║                                                                      ║
║  ┌─────────────────────────────────────────────────────────────┐    ║
║  │  CONTRÔLEURS HTTP          controllers/main.py              │    ║
║  │                                                             │    ║
║  │  • Réception et validation des requêtes HTTP                │    ║
║  │  • Vérification d'identité (_get_etudiant, _get_entreprise) │    ║
║  │  • Traitement des fichiers uploadés (Base64)                │    ║
║  │  • Appel des méthodes métier sur les modèles                │    ║
║  │  • Rendu des templates QWeb et envoi de la réponse HTML     │    ║
║  │                                                             │    ║
║  │  Routes exposées : /iit/etudiant · /iit/entreprise          │    ║
║  │                    /iit/enseignant · /iit/encadreur          │    ║
║  │                    /iit/offres · /iit/dossier · /web/login  │    ║
║  └──────────────────────────┬──────────────────────────────────┘    ║
║                             │                                        ║
║  ┌──────────────────────────▼──────────────────────────────────┐    ║
║  │  MODÈLES ORM (logique métier)       models/*.py             │    ║
║  │                                                             │    ║
║  │  • 20 modèles : iit.stage, iit.candidature,                 │    ║
║  │    iit.offre.stage, iit.demande.stage, iit.convention,      │    ║
║  │    iit.rapport.stage, iit.evaluation, iit.soutenance…       │    ║
║  │                                                             │    ║
║  │  • Validation des contraintes métier (@api.constrains)      │    ║
║  │  • Calcul des champs dérivés (@api.depends)                 │    ║
║  │  • Séquences de référencement automatique                   │    ║
║  │  • Tracking des modifications (mail.thread)                 │    ║
║  └──────────────────────────┬──────────────────────────────────┘    ║
║                             │                                        ║
║  ┌──────────────────────────▼──────────────────────────────────┐    ║
║  │  TEMPLATES QWEB (rendu des vues)    views/portal_*.xml      │    ║
║  │                                                             │    ║
║  │  • Génération dynamique du HTML à partir des données        │    ║
║  │  • Logique d'affichage conditionnelle (t-if, t-foreach)     │    ║
║  │  • Protection CSRF sur tous les formulaires POST            │    ║
║  └─────────────────────────────────────────────────────────────┘    ║
║                                                                      ║
║  Sécurité : Groupes Odoo · ACL · Vérifications contrôleurs · CSRF   ║
╚══════════════════════════╤═══════════════════════════════════════════╝
                           │
                           │  ORM Odoo (requêtes SQL générées automatiquement)
                           │  SELECT · INSERT · UPDATE · DELETE
                           │
╔══════════════════════════▼═══════════════════════════════════════════╗
║                  COUCHE 3 — DONNÉES (Tier Base de données)           ║
║                                                                      ║
║                        PostgreSQL 14+                                ║
║                                                                      ║
║  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐               ║
║  │ iit_stage    │  │iit_candidature│  │iit_offre_stage│              ║
║  │ iit_etudiant │  │iit_convention │  │iit_demande…  │              ║
║  │ iit_entreprise│ │iit_document  │  │iit_evaluation│               ║
║  └──────────────┘  └──────────────┘  └──────────────┘               ║
║                                                                      ║
║  • Tables relationnelles générées automatiquement par l'ORM Odoo    ║
║  • Stockage des fichiers binaires (CV, rapports, PDF) en filestore   ║
║  • Contraintes SQL (UNIQUE, NOT NULL, clés étrangères)               ║
╚══════════════════════════════════════════════════════════════════════╝
```

---

#### Flux d'une requête de bout en bout

Exemple : un étudiant soumet sa candidature à une offre de stage.

```
  NAVIGATEUR                 SERVEUR ODOO 17                POSTGRESQL
  (Tier 1)                   (Tier 2)                       (Tier 3)
     │                           │                               │
     │  POST /iit/offres/5/postuler                              │
     │  + lettre.pdf + cv.pdf    │                               │
     │  + demande.pdf            │                               │
     │ ─────────────────────────►│                               │
     │                           │  1. Vérification CSRF         │
     │                           │  2. _get_etudiant()           │
     │                           │     ──────────────────────────►
     │                           │     SELECT * FROM iit_etudiant│
     │                           │     WHERE user_id = [session] │
     │                           │     ◄──────────────────────────
     │                           │  3. Encodage fichiers Base64  │
     │                           │  4. Vérification candidature  │
     │                           │     existante                 │
     │                           │     ──────────────────────────►
     │                           │     SELECT COUNT(*) FROM      │
     │                           │     iit_candidature WHERE     │
     │                           │     etudiant_id=X, offre_id=5 │
     │                           │     ◄──────────────────────────
     │                           │  5. Création candidature      │
     │                           │     ──────────────────────────►
     │                           │     INSERT INTO iit_candidature│
     │                           │     ◄──────────────────────────
     │                           │  6. redirect('/iit/etudiant') │
     │  ◄─────────────────────── │                               │
     │  HTTP 302 → tableau bord  │                               │
```

---

#### Architecture MVC dans Odoo

```
        MODÈLE                  VUE                   CONTRÔLEUR
     models/*.py           views/portal_*.xml      controllers/main.py
         │                        │                        │
         │  Définit la            │  Affiche les           │  Reçoit les
         │  structure des         │  données via           │  requêtes HTTP,
         │  données et la         │  des templates         │  orchestre les
         │  logique métier        │  QWeb (HTML)           │  échanges M ↔ V
         │                        │                        │
         └────────────────────────┴────────────────────────┘
                        Framework Odoo 17
```

---

### 1.2 Technologies côté serveur

#### Odoo 17
Odoo est le framework applicatif central. Il fournit :
- Un **ORM** (Object-Relational Mapping) qui mappe automatiquement les classes Python vers des tables PostgreSQL
- Un **système de routing HTTP** pour exposer les routes des portails web
- Un **moteur de templates QWeb** pour générer les pages HTML côté serveur
- Un **gestionnaire de sécurité** (groupes, ACL, règles d'enregistrement)
- Un **système de séquences** pour la numérotation automatique des enregistrements
- Un **moteur de rapports PDF** (pour la demande de stage officielle)
- Le module **mail** pour le tracking des champs et le fil de discussion sur les enregistrements

#### Python 3.10+
Langage principal du module. Utilisé pour :
- La définition des modèles de données (`models/*.py`)
- La logique métier (validations, contraintes, méthodes calculées)
- Les contrôleurs HTTP (`controllers/main.py`) qui reçoivent les requêtes et renvoient les réponses
- Le traitement des fichiers uploadés (encodage Base64 des binaires)

#### PostgreSQL 14+
Base de données relationnelle gérée par l'ORM Odoo. Chaque modèle Python correspond à une table SQL. Les relations (Many2one, One2many, Many2many) sont traduites en clés étrangères ou tables de liaison.

---

### 1.3 Technologies côté client (portails web)

#### QWeb (templates XML)
Moteur de rendu de pages HTML d'Odoo. Les templates sont définis dans des fichiers XML (`views/portal_*.xml`) et interprétés côté serveur. Ils permettent d'injecter des données Python directement dans le HTML :

```xml
<!-- Exemple : affichage conditionnel selon le statut -->
<t t-if="cand.statut == 'acceptee'">
    <span class="badge-green">Acceptée</span>
</t>
<t t-elif="cand.statut == 'refusee'">
    <span class="badge-red">Refusée</span>
</t>
```

#### HTML5 / CSS3
Chaque portail dispose de sa propre feuille de style dans `static/src/css/`. L'interface utilise :
- Un **système de grille CSS** (Grid et Flexbox) pour la mise en page responsive
- Des **variables CSS** pour la cohérence des couleurs (`--iit-primary`, `--iit-green`, `--iit-orange`)
- Des **animations CSS** (`@keyframes`) pour les transitions et effets visuels

#### JavaScript (vanilla)
Utilisé de façon légère pour les interactions sans rechargement de page :
- Ouverture/fermeture des menus déroulants
- Prévisualisation du nom de fichier lors d'un upload
- Soumission automatique du formulaire après sélection d'un fichier

---

### 1.4 Dépendances Odoo déclarées

Dans `__manifest__.py`, le module dépend de 4 modules Odoo natifs :

| Module | Rôle dans le projet |
|--------|---------------------|
| `base` | Modèles fondamentaux : `res.users`, `res.partner`, groupes de sécurité |
| `mail` | Tracking des changements de statut, fil de discussion sur les enregistrements |
| `web` | Interface backend Odoo, assets JS/CSS frontend |
| `portal` | Gestion des sessions utilisateur sur les portails web publics |

---

### 1.5 Structure complète des fichiers

```
iit_gestion_stages/
│
├── __manifest__.py              # Déclaration, version, dépendances
├── __init__.py
│
├── controllers/
│   └── main.py                  # ~2 200 lignes — tous les contrôleurs HTTP
│
├── models/                      # 20 modèles de données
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
│   ├── iit_soutenance.py
│   ├── iit_stage.py
│   └── iit_universite.py
│
├── security/
│   ├── iit_security.xml         # Définition des 5 groupes de sécurité
│   └── ir.model.access.csv      # Droits CRUD sur chaque modèle
│
├── data/
│   └── iit_sequences_data.xml   # Séquences de référencement automatique
│
├── views/
│   ├── portal_login.xml
│   ├── portal_register.xml
│   ├── portal_etudiant_dashboard.xml
│   ├── portal_etudiant_demande_stage.xml
│   ├── portal_etudiant_candidatures.xml
│   ├── portal_etudiant_parametres.xml
│   ├── portal_offres.xml
│   ├── portal_dossier.xml
│   ├── portal_depot_rapport.xml
│   ├── portal_enseignant_*.xml  (dashboard, étudiants, rapports, paramètres)
│   ├── portal_entreprise_*.xml  (dashboard, offres, candidatures, stagiaires…)
│   ├── portal_encadreur_*.xml   (dashboard, évaluation, paramètres)
│   ├── report_demande_stage.xml # Rapport PDF demande officielle IIT
│   └── iit_*_views.xml          # Vues backend Odoo (formulaires, listes)
│
├── static/src/
│   ├── css/                     # 1 fichier CSS par portail
│   └── js/                      # Scripts d'interaction légère
│
└── wizard/                      # Assistants pour actions complexes
    ├── iit_wizard_affecter_encadreur.py
    ├── iit_wizard_archiver_annee.py
    ├── iit_wizard_generer_convention.py
    ├── iit_wizard_planifier_soutenance.py
    └── iit_wizard_valider_rapport.py
```

---

### 1.6 Séquences de référencement automatique

Chaque objet métier reçoit automatiquement une référence unique à sa création :

| Objet | Format | Exemple |
|-------|--------|---------|
| `iit.candidature` | `CAND/AAAA/XXXX` | CAND/2026/0001 |
| `iit.stage` | `STG/AAAA/XXXX` | STG/2026/0012 |
| `iit.demande.stage` | `DEM/AAAA/XXXX` | DEM/2026/0003 |
| `iit.filiere` | `FIL/XXXX` | FIL/0001 |

---

## 2. Implémentation de la sécurité et du contrôle d'accès

### 2.1 Les cinq groupes de sécurité

Définis dans `security/iit_security.xml`, les groupes sont rattachés à la catégorie **"IIT Gestion des Stages"** visible dans le backend Odoo sous *Paramètres → Utilisateurs*.

```xml
<!-- Exemple de déclaration d'un groupe -->
<record id="group_etudiant" model="res.groups">
    <field name="name">Etudiant</field>
    <field name="category_id" ref="module_category_iit_stages"/>
</record>
```

| Identifiant technique | Nom dans Odoo | Portail dédié |
|----------------------|---------------|---------------|
| `group_etudiant` | Etudiant | `/iit/etudiant` |
| `group_enseignant` | Enseignant Encadreur | `/iit/enseignant` |
| `group_entreprise` | Entreprise | `/iit/entreprise` |
| `group_encadreur_entreprise` | Encadreur Entreprise | `/iit/encadreur` |
| `group_administrateur` | Administrateur IIT | `/web` (backend) |

---

### 2.2 Droits d'accès aux modèles (ACL)

Définis dans `security/ir.model.access.csv`, les droits CRUD sont accordés à `base.group_user` (tout utilisateur authentifié) sur l'ensemble des modèles :

```
id,name,model_id,group_id,perm_read,perm_write,perm_create,perm_unlink
access_iit_stage,…,iit_gestion_stages.model_iit_stage,base.group_user,1,1,1,1
access_iit_candidature,…,model_iit_candidature,base.group_user,1,1,1,1
...
```

> Le contrôle d'accès granulaire (qui peut voir quoi) est géré **au niveau des contrôleurs HTTP**, pas au niveau des ACL. Ce choix architectural simplifie les règles ORM tout en maintenant l'isolation des données dans le code Python.

---

### 2.3 Vérification d'identité dans les contrôleurs

Chaque portail implémente des méthodes privées de résolution d'acteur. Ces méthodes récupèrent l'enregistrement métier lié à l'utilisateur connecté :

```python
def _get_etudiant(self):
    """Retourne l'étudiant lié à l'utilisateur connecté, ou None."""
    return request.env['iit.etudiant'].sudo().search(
        [('user_id', '=', request.env.user.id)], limit=1
    )

def _get_entreprise(self):
    """Retourne l'entreprise liée à l'utilisateur connecté, ou None."""
    return request.env['iit.entreprise'].sudo().search(
        [('user_id', '=', request.env.user.id)], limit=1
    )
```

Chaque route protégée commence systématiquement par cette vérification :

```python
@http.route('/iit/etudiant', type='http', auth='user')
def etudiant_dashboard(self, **kw):
    etudiant = self._get_etudiant()
    if not etudiant:
        return request.redirect('/web/login')
    # suite de la logique…
```

Si l'utilisateur connecté ne correspond à aucun acteur connu, il est redirigé vers la page de connexion.

---

### 2.4 Isolation des données entre acteurs

Un acteur ne peut jamais accéder aux données d'un autre acteur. Cette règle est vérifiée explicitement pour chaque accès à un enregistrement par son identifiant :

```python
# Un enseignant ne peut voir que les étudiants qu'il encadre
@http.route('/iit/enseignant/etudiants/<int:etudiant_id>', auth='user')
def enseignant_etudiant_detail(self, etudiant_id, **kw):
    enseignant = self._get_enseignant()
    etudiant = request.env['iit.etudiant'].sudo().browse(etudiant_id)
    # Vérification que l'étudiant est bien encadré par cet enseignant
    if etudiant.encadreur_academique_id.id != enseignant.id:
        return request.redirect('/iit/enseignant/etudiants')
```

```python
# Une entreprise ne peut voir que ses propres candidatures
@http.route('/iit/entreprise/candidatures/<int:cand_id>', auth='user')
def entreprise_candidature_detail(self, cand_id, **kw):
    entreprise = self._get_entreprise()
    cand = request.env['iit.candidature'].sudo().browse(cand_id)
    if cand.entreprise_id.id != entreprise.id:
        return request.redirect('/iit/entreprise/candidatures')
```

---

### 2.5 Protection des téléchargements de fichiers

Chaque route de téléchargement vérifie que l'acteur demandeur est bien propriétaire du fichier :

```python
# Route exclusive à l'entreprise pour télécharger la demande de stage d'un candidat
@http.route('/iit/entreprise/candidatures/<int:cand_id>/demande/download', auth='user')
def entreprise_candidature_demande_download(self, cand_id, **kw):
    entreprise = self._get_entreprise()
    if not entreprise:
        return request.redirect('/web/login')
    cand = request.env['iit.candidature'].sudo().browse(cand_id)
    # Double vérification : la candidature appartient à cette entreprise
    if cand.entreprise_id.id != entreprise.id:
        return request.redirect('/iit/entreprise/candidatures')
    # Décodage et envoi du fichier
    content = base64.b64decode(cand.demande_stage_fichier)
    ...
```

---

### 2.6 Protection CSRF (Cross-Site Request Forgery)

Tous les formulaires HTML qui effectuent une action POST (soumission de candidature, dépôt de document, décision sur une candidature, etc.) incluent un token CSRF généré par Odoo :

```xml
<form method="post" action="/iit/dossier/document/uploader" enctype="multipart/form-data">
    <input type="hidden" name="csrf_token" t-att-value="request.csrf_token()"/>
    <!-- champs du formulaire -->
</form>
```

Odoo valide ce token à chaque requête POST. Toute requête sans token valide est automatiquement rejetée.

---

### 2.7 Gestion de l'authentification

#### Connexion
- Route : `/web/login` (contrôleur Odoo natif étendu)
- L'utilisateur saisit son email et son mot de passe
- Odoo vérifie les identifiants en base
- En cas de succès, une session est créée et l'utilisateur est redirigé vers son portail selon son rôle

#### Inscription
- Route : `/iit/inscription` (publique, sans authentification)
- L'utilisateur remplit un formulaire selon son type (étudiant, entreprise, enseignant, encadreur)
- Le compte est créé en attente d'activation
- **L'administrateur doit activer manuellement le compte** depuis le backend Odoo

#### Déconnexion
- Route : `/web/session/logout`
- La session est détruite côté serveur

---

### 2.8 Journal d'audit

Toutes les actions sensibles sont tracées dans le modèle `iit.journal.audit` avec les informations suivantes : utilisateur, action effectuée, date/heure, adresse IP. Cela permet à l'administration de retracer toute activité anormale.

---

### 2.9 Contraintes métier comme sécurité fonctionnelle

Au-delà des droits d'accès, des contraintes SQL et Python empêchent les incohérences de données :

```python
# Un étudiant ne peut postuler qu'une seule fois à la même offre
_sql_constraints = [
    ('unique_candidature', 'UNIQUE(etudiant_id, offre_id)',
     'Vous avez déjà postulé à cette offre de stage !')
]

# La note finale doit être entre 0 et 20
@api.constrains('note_finale')
def _check_note(self):
    if self.note_finale and not (0 <= self.note_finale <= 20):
        raise ValidationError('La note finale doit être entre 0 et 20 !')

# Un encadreur entreprise ne peut superviser qu'un seul stagiaire à la fois
@api.constrains('encadreur_entreprise_id')
def _check_encadreur_entreprise_unique(self):
    ...
```

---

## 3. Développement des fonctionnalités clés

### 3.1 Publication et gestion des offres de stage

**Acteur :** Entreprise

L'entreprise crée une offre via le formulaire `/iit/entreprise/offre` en renseignant :
- Titre du poste, domaine d'activité, description complète
- Durée (en semaines), date limite de candidature
- Nombre de places disponibles, profil et compétences recherchés

Le modèle `iit.offre.stage` calcule automatiquement le nombre de candidatures reçues (`nombre_candidatures`, champ calculé). Lorsque ce nombre atteint `nombre_places`, le bouton "Postuler" devient inactif pour les étudiants.

Les offres en statut **Ouverte** sont visibles publiquement sur `/iit/offres`, accessible sans connexion, avec filtres par domaine, durée et statut.

---

### 3.2 Candidature à une offre (avec 3 pièces jointes)

**Acteur :** Étudiant

Lors de la postulation, l'étudiant doit joindre trois documents :

| Document | Champ dans `iit.candidature` | Format accepté |
|----------|------------------------------|----------------|
| Lettre de motivation | `lettre_motivation_fichier` | PDF, DOC, DOCX |
| CV | `cv` | PDF |
| Demande de stage IIT | `demande_stage_fichier` | PDF |

Le contrôleur gère l'upload de chaque fichier en Base64 :

```python
lettre_file = request.httprequest.files.get('lettre_motivation_fichier')
if lettre_file and lettre_file.filename:
    vals['lettre_motivation_fichier'] = base64.b64encode(lettre_file.read())
    vals['lettre_motivation_nom'] = lettre_file.filename
```

**Règles métier appliquées à la soumission :**
- L'étudiant ne peut postuler qu'une seule fois par offre (contrainte SQL UNIQUE)
- Un étudiant avec un stage actif ne peut plus postuler
- Si la candidature est **acceptée** par l'entreprise, un stage et un dossier de stage sont créés automatiquement, et toutes les autres candidatures de cet étudiant sont automatiquement refusées

---

### 3.3 Demande de stage officielle IIT

**Acteur :** Étudiant

Le module génère une lettre officielle à l'en-tête de l'IIT, pré-remplie avec les données de l'étudiant. L'étudiant renseigne uniquement les champs modifiables (destinataire, date) ; le corps du texte est verrouillé.

Le modèle `iit.demande.stage` stocke :

| Champ | Description |
|-------|-------------|
| `date_lettre` | Date de la lettre |
| `destinataire_titre` | Monsieur / Madame |
| `destinataire_poste` | Poste du destinataire |
| `destinataire_entreprise` | Nom de l'entreprise ciblée |
| `statut` | brouillon → soumise → validée / rejetée |

La route `/iit/etudiant/demande/{id}/pdf` génère un PDF via le moteur de rapports Odoo (`report_demande_stage.xml`). Ce PDF est ensuite joint par l'étudiant lors de sa candidature.

---

### 3.4 Traitement des candidatures côté entreprise

**Acteur :** Entreprise

La page de détail d'une candidature (`/iit/entreprise/candidatures/{id}`) affiche :
- Le profil complet de l'étudiant (nom, filière, niveau, email)
- L'offre ciblée (titre, durée, date limite)
- Les 3 pièces jointes téléchargeables (lettre, CV, demande de stage)
- Un formulaire de décision

**Accepter une candidature :**
1. L'entreprise définit les dates de début et de fin du stage
2. Le contrôleur valide la cohérence des dates (date fin > date début)
3. Le stage est créé automatiquement avec les dates choisies
4. Un dossier de stage vide est créé et lié au stage
5. L'étudiant est notifié de l'acceptation

**Refuser une candidature :**
1. Le statut passe à `refusee`
2. L'étudiant est notifié avec le motif

---

### 3.5 Suivi du dossier de stage et progression

**Acteur :** Étudiant

Le dossier de stage (`/iit/dossier`) affiche une **timeline en 7 étapes** avec une barre de progression globale. Chaque étape passe au vert dès qu'un document correspondant est déposé (même en attente de validation) :

| N° | Étape | Condition de complétion |
|----|-------|------------------------|
| 1 | Demande de stage | Document `demande_stage` déposé OU demande validée par admin |
| 2 | Convention de stage | Document `convention` déposé OU convention signée |
| 3 | Démarrage du stage | Stage en statut `en_cours`, `termine` ou `valide` |
| 4 | Rapport intermédiaire | Document ou rapport intermédiaire existant |
| 5 | Rapport final | Document ou rapport final existant |
| 6 | Soutenance | Soutenance en statut `terminee` |
| 7 | Résultat final | Stage en statut `valide` |

Le pourcentage est calculé côté serveur :

```python
etapes = [
    bool((demande and demande.statut == 'validee') or doc_demande),
    bool((convention and convention.statut == 'signee') or doc_convention_doc),
    bool(stage and stage.statut in ['en_cours', 'termine', 'valide']),
    bool((rapport_intermediaire and rapport_intermediaire.statut == 'valide')
         or doc_rapport_inter or rapport_intermediaire),
    bool((rapport_final and rapport_final.statut == 'valide')
         or doc_rapport_final_dossier or rapport_final),
    bool(soutenance and soutenance.statut == 'terminee'),
    bool(stage and stage.statut == 'valide'),
]
pct_progression = round(sum(etapes) / len(etapes) * 100)
```

---

### 3.6 Dépôt et validation des rapports

**Acteurs :** Étudiant (dépôt) → Enseignant (validation)

L'étudiant dépose ses rapports via `/iit/rapport/deposer`. Le fichier est stocké en Base64 dans le modèle `iit.rapport.stage`.

L'enseignant reçoit une notification et accède au rapport via son portail :
- **Valider** → statut passe à `valide`, l'étudiant est notifié
- **Rejeter** → saisie d'un motif, statut passe à `rejete`, l'étudiant corrige et redépose

Cycle de vie d'un rapport :
```
depose → en_cours_correction ↔ valide
                              ↘ rejete
```

---

### 3.7 Évaluation du stagiaire

**Acteurs :** Encadreur Entreprise + Enseignant

Deux évaluations indépendantes sont réalisées en parallèle :

**Évaluation entreprise** (`iit.evaluation`, type `entreprise`) :

| Critère | Champ |
|---------|-------|
| Compétences techniques | `competences_techniques` |
| Compétences relationnelles | `competences_relationnelles` |
| Ponctualité et assiduité | `ponctualite` |
| Respect des délais | `respect_delais` |
| Comportement professionnel | `comportement_professionnel` |
| Note globale | `note_globale` |
| Appréciation | `appreciation` |

**Évaluation académique** (`iit.evaluation`, type `academique`) :
- Qualité du rapport, note finale sur 20

Les deux évaluations doivent être reçues pour que le dossier d'évaluation soit considéré complet.

---

### 3.8 Planification des soutenances et délibération

**Acteur :** Administrateur

L'administrateur crée une soutenance depuis le backend :
1. Sélectionner le stage concerné
2. Définir la date, l'heure et la salle
3. Constituer le jury (président + membres enseignants)
4. Enregistrer → les participants sont notifiés

Après la soutenance :
1. Saisir la note finale de délibération
2. Décision : **Admis** → stage validé / **Ajourné** → stage en attente

---

### 3.9 Gestion des encadreurs entreprise

**Acteur :** Entreprise

L'entreprise peut créer des encadreurs entreprise depuis ses paramètres. Un compte utilisateur Odoo est associé à chaque encadreur pour accéder au portail `/iit/encadreur`. L'entreprise affecte ensuite un encadreur à chaque stagiaire depuis la page **Stagiaires**.

Contrainte : un encadreur entreprise ne peut superviser qu'**un seul stagiaire actif à la fois**.

---

### 3.10 Archivage de fin d'année

**Acteur :** Administrateur

Via le wizard `iit_wizard_archiver_annee`, l'administrateur clôture l'année académique :
1. Vérification que tous les dossiers sont complets
2. Génération des statistiques de l'année
3. Archivage de tous les dossiers en base de données
4. Verrouillage des enregistrements archivés
5. Journalisation de l'archivage dans `iit.journal.audit`
6. Création de la nouvelle année académique

---

## 4. Guide de prise en main et transfert de compétences

### 4.1 Installation du module

```bash
# 1. Placer le dossier iit_gestion_stages dans le répertoire addons Odoo
cp -r iit_gestion_stages /chemin/vers/odoo/addons/

# 2. Installer le module
python odoo-bin -i iit_gestion_stages -d [nom_base_de_données]

# 3. Après modification du code, mettre à jour
python odoo-bin -u iit_gestion_stages -d [nom_base_de_données]
```

---

### 4.2 Configuration initiale (à faire une seule fois)

Se connecter au backend Odoo : `http://[serveur]/web`

#### Étape 1 — Configurer l'université et les filières
1. Aller dans **IIT Stages → Configuration → Université**
2. Créer la fiche IIT : nom, adresse, ville, email, site web
3. Aller dans **Configuration → Filières**
4. Créer chaque filière (Informatique et Génie Logiciel, Réseaux et Télécoms, Finance et Comptabilité, etc.)

#### Étape 2 — Créer l'année académique active
1. Aller dans **IIT Stages → Configuration → Années académiques**
2. Créer une nouvelle année (exemple : 2025-2026)
3. Cocher **Année active** — cette année sera associée à tous les nouveaux stages

#### Étape 3 — Créer les premiers comptes utilisateurs
1. Aller dans **IIT Stages → Utilisateurs**
2. Pour chaque utilisateur : renseigner nom, prénom, email, et le groupe de sécurité correspondant
3. Activer le compte (cocher **Actif**)

> **Alternative :** laisser les utilisateurs s'inscrire via `http://[serveur]/iit/inscription` et valider leurs comptes depuis le backend.

---

### 4.3 Guide étudiant — Pas à pas

**Connexion :** `http://[serveur]/web/login` → redirection automatique vers `/iit/etudiant`

#### Créer et télécharger la demande de stage officielle IIT

La demande de stage est une lettre officielle de l'IIT destinée à l'entreprise. Elle doit être créée **avant** de postuler à une offre.

1. Dans le menu, cliquer sur **Demandes de stage**
2. Cliquer sur **+ Nouvelle demande de stage**
3. Renseigner :
   - La **date** de la lettre
   - Le **titre** du destinataire (Monsieur / Madame)
   - Le **poste** du destinataire (ex : Directeur des Ressources Humaines du)
   - Le **nom de l'entreprise** en majuscules
4. Cliquer **Enregistrer la demande**
5. Cliquer **Télécharger PDF** pour obtenir la lettre au format PDF officiel IIT
6. Conserver ce fichier PDF — il sera joint lors de la candidature

#### Postuler à une offre de stage

1. Aller dans **Offres de stage**
2. Parcourir les offres, utiliser les filtres (domaine, durée)
3. Cliquer **Postuler** sur une offre ouverte
4. Téléverser les 3 documents obligatoires :
   - **Lettre de motivation** : fichier PDF ou DOC rédigé par l'étudiant
   - **CV** : fichier PDF
   - **Demande de stage IIT** : le PDF généré à l'étape précédente (lien direct disponible pour le créer si pas encore fait)
5. Cliquer **Soumettre ma candidature**
6. Suivre le statut dans **Mes candidatures** (Soumise / En cours d'examen / Acceptée / Refusée)

#### Suivre son dossier de stage

Une fois la candidature acceptée, un dossier de stage est automatiquement créé.

1. Aller dans **Mon dossier**
2. La **timeline** affiche les 7 étapes avec des indicateurs visuels :
   - Cercle **vert** = étape complète
   - Cercle **orange** = étape en cours / action requise
   - Cercle **gris** = étape non atteinte
3. Dans la section **Documents du dossier** (à droite) :
   - Chaque document requis est listé avec son statut
   - Cliquer **Déposer** pour uploader un fichier (convention, rapports…)
   - Les documents déposés passent en statut **Déposé — en attente** puis **Validé** après vérification

#### Déposer un rapport de stage

1. Aller dans **Mes rapports**
2. Sélectionner le type de rapport (Intermédiaire ou Final)
3. Saisir le titre du rapport
4. Téléverser le fichier PDF
5. Cliquer **Déposer le rapport**
6. Suivre le statut : **Déposé** → **Validé** / **Rejeté**
7. En cas de rejet, lire les commentaires de l'enseignant, corriger et redéposer

---

### 4.4 Guide entreprise — Pas à pas

**Connexion :** `http://[serveur]/web/login` → redirection vers `/iit/entreprise`

#### Publier une offre de stage

1. Aller dans **Mes offres → + Nouvelle offre**
2. Renseigner tous les champs :
   - **Titre** du poste de stage
   - **Domaine** (développement web, IA, réseaux, etc.)
   - **Description** détaillée du stage
   - **Durée** (nombre de semaines)
   - **Date limite** de candidature
   - **Nombre de places** disponibles
   - **Profil** recherché et **Compétences** requises
3. Cliquer **Publier l'offre** — l'offre est immédiatement visible par les étudiants
4. Pour fermer une offre : aller dans **Mes offres**, cliquer sur l'offre → **Fermer**

#### Traiter une candidature

1. Aller dans **Candidatures**
2. Utiliser les onglets pour filtrer : **Toutes / En attente / En cours / Acceptées / Refusées**
3. Cliquer sur une candidature pour voir le dossier complet :
   - Profil de l'étudiant (filière, niveau, date de candidature)
   - Offre ciblée
   - **Télécharger la lettre de motivation** (bouton violet clair)
   - **Télécharger le CV** (bouton bleu)
   - **Télécharger la demande de stage IIT** (bouton violet)
4. Prendre une décision :
   - **Accepter** → définir la date de début et la date de fin du stage → cliquer **Accepter et créer le stage**
   - **Refuser** → cliquer **Refuser la candidature**

> Lorsqu'une candidature est acceptée, un stage est créé automatiquement et toutes les autres candidatures en cours de l'étudiant sont automatiquement refusées.

#### Gérer les encadreurs et les affecter aux stagiaires

1. Aller dans **Paramètres**
2. Section **Mes encadreurs** → cliquer **+ Ajouter un encadreur**
3. Renseigner : nom, prénom, email, poste, numéro employé
4. L'encadreur reçoit ses identifiants de connexion
5. Aller dans **Stagiaires**
6. Cliquer sur un stagiaire → sélectionner un encadreur dans la liste → **Confirmer**

---

### 4.5 Guide encadreur entreprise — Pas à pas

**Connexion :** `http://[serveur]/web/login` → redirection vers `/iit/encadreur`

#### Remplir la fiche d'évaluation du stagiaire

1. Sur le tableau de bord, voir les stagiaires qui vous sont assignés
2. Cliquer sur **Évaluer** pour un stagiaire
3. Renseigner les 5 critères d'évaluation (notes sur 5 ou 10 selon le critère) :
   - Compétences techniques
   - Compétences relationnelles
   - Ponctualité et assiduité
   - Respect des délais
   - Comportement professionnel
4. Saisir une **note globale** et une **appréciation** textuelle
5. Cliquer **Soumettre l'évaluation**

> L'évaluation ne peut être soumise qu'une seule fois. Vérifiez toutes les informations avant de valider.

---

### 4.6 Guide enseignant — Pas à pas

**Connexion :** `http://[serveur]/web/login` → redirection vers `/iit/enseignant`

#### Consulter et suivre ses étudiants

1. Aller dans **Mes étudiants**
2. Filtrer par filière, niveau ou statut du stage
3. Cliquer sur un étudiant pour voir :
   - Informations personnelles et académiques
   - Avancement du stage (statut, dates, entreprise)
   - Rapports déposés
   - Évaluation en cours

#### Valider ou rejeter un rapport

1. Aller dans **Rapports**
2. Filtrer par type (Intermédiaire / Final) ou statut (Déposé / En attente)
3. Cliquer sur un rapport
4. Cliquer **Télécharger** pour lire le rapport
5. Optionnel : ajouter des **commentaires**
6. Choisir :
   - **Valider le rapport** → l'étudiant est notifié de la validation
   - **Rejeter le rapport** → saisir un motif obligatoire → l'étudiant est notifié et doit corriger

---

### 4.7 Guide administrateur — Backend Odoo

**Connexion :** `http://[serveur]/web` avec un compte de type **Administrateur IIT**

#### Activer un compte en attente

1. Aller dans **Paramètres → Utilisateurs et Sociétés → Utilisateurs**
2. Filtrer sur les comptes inactifs
3. Ouvrir le compte → cocher **Actif** → enregistrer

#### Valider une demande de stage

1. Aller dans **IIT Stages → Demandes de stage**
2. Ouvrir une demande en statut **Soumise**
3. Vérifier les informations
4. Cliquer **Valider** (ou **Rejeter** avec motif)

#### Affecter un encadreur académique

1. Aller dans **IIT Stages → Stages**
2. Ouvrir un stage
3. Dans le champ **Encadreur académique**, sélectionner un enseignant disponible
4. Enregistrer — l'enseignant est notifié de l'affectation

#### Planifier une soutenance

1. Aller dans **IIT Stages → Soutenances → Créer**
2. Sélectionner le stage concerné
3. Définir la date, l'heure et la salle
4. Ajouter les membres du jury (président + membres enseignants)
5. Enregistrer — les membres du jury et l'étudiant sont notifiés

#### Délibérer et clôturer une soutenance

1. Ouvrir la soutenance
2. Cliquer **Effectuer la soutenance**
3. Saisir la note finale de délibération
4. Décision :
   - **Admis** → le stage passe en statut `valide`
   - **Ajourné** → le stage reste en attente

#### Archiver l'année académique

1. Aller dans **Configuration → Années académiques**
2. Ouvrir l'année en cours
3. Cliquer **Archiver l'année**
4. Confirmer l'archivage
5. Créer la nouvelle année académique et la marquer **Active**

---

### 4.8 Maintenance courante

#### Mettre à jour le module après modification du code

```bash
python odoo-bin -u iit_gestion_stages -d [nom_base]
```

#### Sauvegarder les données

```bash
# Sauvegarde de la base de données
pg_dump -U odoo [nom_base] > backup_$(date +%Y%m%d).sql

# Sauvegarde des fichiers uploadés (CV, rapports, PDF…)
cp -r ~/.local/share/Odoo/filestore/[nom_base] /chemin/sauvegarde/
```

#### Vérifications périodiques recommandées

| Fréquence | Action |
|-----------|--------|
| Début d'année scolaire | Créer la nouvelle année académique, la marquer active |
| Chaque semaine | Vérifier les comptes en attente d'activation |
| Chaque mois | Consulter le journal d'audit |
| Fin d'année scolaire | Lancer l'archivage via le wizard |

#### Résolution des problèmes courants

| Symptôme | Cause probable | Solution |
|----------|----------------|----------|
| Étudiant redirigé vers login après connexion | Compte non lié à une fiche étudiant | Vérifier la liaison `user_id` dans la fiche étudiant |
| Progression dossier bloquée à 0% | Aucun document déposé, stage en statut `planifie` | Déposer un document dans la section Documents du dossier |
| Bouton "Postuler" inactif | Stage en cours, offre fermée ou places complètes | Vérifier le statut du stage et de l'offre |
| Entreprise ne voit pas ses candidatures | Compte entreprise non lié à la fiche `iit.entreprise` | Vérifier la liaison `user_id` dans la fiche entreprise |
| PDF de demande de stage vide | Données manquantes dans le formulaire | Vérifier que filière et niveau sont renseignés dans le profil étudiant |
| Erreur upload fichier | Fichier trop lourd (> 5 Mo) ou format non accepté | Compresser le fichier ou le convertir en PDF |

---

*Document technique — Module iit_gestion_stages v17.0.1.0.0*
*Institut Ivoirien de Technologie — Grand-Bassam, Côte d'Ivoire*
