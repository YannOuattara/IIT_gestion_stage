# Mises à jour des Chapitres 7 et 8 du Mémoire
## Nouvelles fonctionnalités intégrées après rédaction initiale

> **Note à l'auteur :** Ce document recense les modifications à apporter aux chapitres 7 et 8 du mémoire
> pour refléter deux fonctionnalités majeures implémentées après la rédaction du texte initial :
> **(1) le système de messagerie interne custom** et **(2) la signature électronique des conventions**.
> Les passages à remplacer, supprimer ou compléter sont indiqués explicitement.

---

## 1. MODIFICATIONS DANS LE CHAPITRE 7

---

### 7.2 — Présentation des interfaces finales de l'application

#### 7.2.1 — Interfaces communes à tous les acteurs *(à compléter)*

Ajouter, après le paragraphe sur la page d'inscription, le paragraphe suivant :

> La messagerie interne constitue un canal de communication transversal accessible à l'ensemble
> des acteurs authentifiés. Elle est accessible depuis chaque portail via l'icône dédiée dans
> la barre de navigation supérieure. Son interface adopte une disposition en deux colonnes :
> la colonne gauche présente la liste des conversations classées par date de dernier message,
> tandis que la colonne droite affiche le fil de la conversation sélectionnée avec la zone de
> saisie d'un nouveau message. Chaque conversation est identifiée par les participants, la date
> et le nombre de messages non lus. Un indicateur numérique positionné sur l'icône de messagerie
> signale en temps réel le nombre de messages en attente de lecture. Ce système permet aux
> étudiants, enseignants, entreprises et encadreurs d'échanger directement au sein de la
> plateforme sans recourir à des outils de communication externes.

---

#### 7.2.2 — Espace étudiant *(à compléter)*

Ajouter, après le paragraphe sur la page du dossier de stage, le paragraphe suivant :

> La page de signature électronique de la convention est accessible depuis la timeline du
> dossier, dès lors que l'administration a envoyé la convention pour signature. Elle présente
> un récapitulatif des informations de la convention — référence, étudiant, entreprise et statut
> actuel des trois signatures — suivi d'un pad de signature numérique constitué d'un canvas
> HTML5. L'étudiant dessine sa signature à l'aide de sa souris ou de son doigt sur écran tactile,
> puis valide en cliquant sur le bouton de confirmation. Une fois la signature enregistrée, la
> page affiche un accusé de réception avec l'image de la signature et la date d'apposition.

---

#### 7.2.4 — Espace entreprise *(à compléter)*

Ajouter, après le paragraphe sur la page de traitement d'une candidature, le paragraphe suivant :

> La page de gestion des stagiaires intègre désormais une colonne dédiée au statut de la
> convention pour chaque stage en cours. Lorsqu'une convention est en attente de signature,
> un bouton Signer apparaît directement dans la ligne du stagiaire concerné. Il conduit
> l'utilisateur vers la page de signature électronique, identique dans sa conception à celle
> de l'espace étudiant, permettant à un représentant de l'entreprise de signer la convention
> depuis son portail sans intervention de l'administration.

---

### 7.3 — Le guide de prise en main

#### 7.3.1 — Guide étudiant *(à compléter)*

Ajouter la procédure suivante après la section « Déposer un rapport de stage » :

> **Communiquer via la messagerie interne :** depuis n'importe quelle page du portail étudiant,
> l'étudiant accède à la messagerie en cliquant sur l'icône d'enveloppe dans la barre de
> navigation. La liste de ses conversations s'affiche à gauche. Pour démarrer une nouvelle
> conversation, il clique sur le bouton Nouvelle conversation, sélectionne le destinataire
> parmi les acteurs disponibles, saisit son message et appuie sur Envoyer. Les réponses
> apparaissent en temps réel dans le fil de la conversation. Le compteur de messages non lus
> se met à jour automatiquement à chaque connexion.
>
> **Signer la convention de stage :** lorsque l'administration envoie la convention pour
> signature, un bouton Signer électroniquement apparaît sur l'étape Convention de la
> timeline du dossier de stage. L'étudiant clique sur ce bouton, dessine sa signature dans
> le cadre prévu à cet effet, puis valide. Sa signature est immédiatement enregistrée et
> le statut de la convention est mis à jour. Il peut consulter à tout moment l'état des
> trois signatures requises — étudiant, entreprise et IIT — depuis cette même page.

---

#### 7.3.2 — Guide entreprise *(à compléter)*

Ajouter la procédure suivante après la section « Gérer les encadreurs et les affecter aux stagiaires » :

> **Signer la convention de stage :** lorsqu'une convention est prête pour signature, un
> bouton Signer apparaît dans la colonne Convention du tableau des stagiaires. En cliquant
> dessus, le représentant de l'entreprise est redirigé vers la page de signature électronique.
> Il y dessine sa signature, valide et reçoit une confirmation immédiate. La convention ne
> peut pas être signée deux fois par la même partie : le bouton est remplacé par un indicateur
> de confirmation dès que la signature est enregistrée.

---

#### 7.3.5 — Guide administrateur *(à compléter)*

Ajouter la procédure suivante après la section « Délibérer et clôturer une soutenance » :

> **Envoyer une convention pour signature et la signer en tant qu'IIT :** depuis
> IIT Stages → Conventions, l'administrateur ouvre la convention liée au stage concerné.
> Après vérification des informations, il clique sur Envoyer pour signature, ce qui
> déclenche le passage de la convention au statut En attente de signatures et rend
> les boutons de signature accessibles aux parties concernées sur leurs portails respectifs.
> Lorsque les signatures de l'étudiant et de l'entreprise sont enregistrées, elles apparaissent
> automatiquement dans la section Signatures électroniques de la fiche convention en lecture
> seule. L'administrateur dessine alors la signature de l'IIT dans le pad dédié au Directeur
> des Études, enregistre le formulaire, puis clique sur Confirmer la signature IIT. Dès lors
> que les trois parties ont signé, la convention bascule automatiquement au statut Signée
> sans intervention supplémentaire.

---

Mettre également à jour le **Tableau 4 — Procédure de maintenance courante** en ajoutant les lignes suivantes :

| Fréquence | Action |
|---|---|
| À chaque nouveau stage | Envoyer la convention pour signature depuis la fiche convention |
| Après signature étudiant et entreprise | Apposer la signature IIT et confirmer depuis le back-office |

---

---

## 2. MODIFICATIONS DANS LE CHAPITRE 8

---

### 8.1.1 — Résultats obtenus par rapport aux objectifs initiaux

**Remplacer** le Tableau 6 par le tableau mis à jour suivant. Deux nouvelles lignes sont à ajouter et deux statuts sont à corriger :

| Objectif | Statut | Observations |
|---|---|---|
| Portail étudiant complet | Atteint | Tableau de bord, candidatures, dossier, rapports, notifications, paramètres |
| Portail enseignant | Atteint | Suivi des étudiants, validation des rapports, planning des soutenances |
| Portail entreprise | Atteint | Gestion des offres, traitement des candidatures, suivi des stagiaires, signature de convention |
| Portail encadreur entreprise | Atteint | Tableau de bord, fiche d'évaluation, notifications, paramètres |
| Interface administrateur | Atteint | Backend Odoo natif avec vues et actions dédiées |
| Génération PDF demande de stage | Atteint | Lettre officielle IIT avec filigrane, armoiries et signature |
| Système de notifications | Atteint | Quatre pages de consultation, marquage individuel et global |
| Gestion documentaire du dossier | Atteint | Upload, téléchargement, validation par type de document |
| Planning des soutenances | Atteint | Filtrage par présidence ou appartenance au jury |
| Timeline de progression | Atteint | Progression dynamique en sept étapes basées sur l'état réel |
| **Messagerie interne entre acteurs** | **Atteint** | **Système de conversations portail/back-office, indicateur de messages non lus, accessible à tous les profils** |
| **Signature électronique des conventions** | **Atteint** | **Pad de signature HTML5 Canvas dans les portails étudiant et entreprise ; widget signature dans le back-office pour l'IIT ; passage automatique en « Signée » quand les trois parties ont signé** |

*Tableau 6 : Résultats par rapport aux objectifs initiaux. Source : Élaboré par l'auteur, 2026*

---

### 8.2.1 — Limites fonctionnelles *(à modifier)*

**Supprimer** les deux points suivants, devenus caducs car les fonctionnalités ont été implémentées :

- ~~Absence de messagerie interne entre acteurs.~~
- ~~Absence de signature électronique.~~

**Reformuler** le point sur la gestion des conventions comme suit *(remplace le point existant)* :

> **Gestion partielle des conventions côté entreprise.** Si l'entreprise peut désormais
> signer électroniquement la convention depuis son portail, la création et l'envoi initial
> de la convention restent de la responsabilité de l'administrateur depuis le back-office
> Odoo. L'entreprise ne dispose pas encore d'une interface lui permettant de générer ou
> de demander une convention de façon autonome. Cette dépendance ponctuelle à
> l'intervention administrative demeure une limite du flux actuel.

Le point sur les notifications reste inchangé et doit être conservé tel quel.

---

### 8.3.1 — Évolutions à court terme *(à modifier)*

**Supprimer** les deux paragraphes suivants, car ces fonctionnalités sont désormais implémentées :

- ~~La signature électronique des conventions viendrait éliminer la dernière étape papier du processus...~~
- ~~La messagerie interne entre acteurs, adossée au chatter Odoo...~~

**Les remplacer** par les deux paragraphes suivants :

> La génération autonome des conventions par les entreprises constitue l'évolution
> prioritaire du flux documentaire. Actuellement, la convention est initiée par
> l'administrateur depuis le back-office avant d'être mise en signature. Permettre à
> une entreprise de déclencher elle-même ce processus depuis son portail, après
> acceptation d'une candidature, supprimerait la dernière dépendance administrative
> dans un flux par ailleurs entièrement numérisé.
>
> L'envoi d'emails automatiques lors des événements clés reste la fonctionnalité
> absente qui aurait le plus d'impact immédiat sur l'adoption de la plateforme.
> Odoo dispose nativement d'un moteur d'envoi d'emails et de templates configurables ;
> l'intégration ne nécessiterait pas un développement lourd, mais représenterait un
> gain considérable pour les utilisateurs peu enclins à se connecter régulièrement
> à la plateforme pour consulter leurs notifications internes.

---

### Tableau 5 — Répertoire des problèmes les plus fréquents *(version complète mise à jour)*

> **Emplacement dans le mémoire :** fin de la section 7.3.5 — Guide administrateur.
> Remplacer intégralement le Tableau 5 existant par le tableau ci-dessous
> (les 5 premières lignes sont inchangées, les 2 dernières sont nouvelles).

| Symptôme | Cause probable | Solution |
|---|---|---|
| Étudiant redirigé vers la connexion après authentification | Compte non lié à une fiche étudiant | Vérifier la liaison entre le compte utilisateur et la fiche étudiant |
| Progression du dossier bloquée à 0% | Aucun document déposé, stage en statut planifie | Déposer un premier document dans la section Documents du dossier |
| Bouton « Postuler » inactif | Stage en cours, offre fermée ou places complètes | Vérifier le statut du stage actif et de l'offre concernée |
| PDF de demande de stage vide | Filière ou niveau manquant dans le profil étudiant | Compléter le profil étudiant avant de générer le PDF |
| Erreur lors de l'upload d'un fichier | Fichier trop lourd ou format non accepté | Compresser le fichier ou le convertir en PDF |
| Bouton « Signer électroniquement » absent dans le dossier | Convention non envoyée pour signature ou déjà signée par l'étudiant | Vérifier depuis le back-office que la convention est bien au statut « En attente de signatures » |
| Le canvas de signature ne répond pas à la souris ou au toucher | Fichier JavaScript `iit_signature_pad.js` non chargé (cache navigateur) | Vider le cache du navigateur ou forcer le rechargement avec Ctrl+Maj+R |

*Tableau 5 : Répertoire des problèmes les plus fréquents et leur solution. Source : Élaboré par l'auteur, 2026*

---

---

## 3. RÉSUMÉ DES FICHIERS CRÉÉS OU MODIFIÉS

Le tableau suivant récapitule les fichiers impactés par les deux nouvelles fonctionnalités,
pour référence technique dans le mémoire ou en annexe.

### Messagerie interne (feature/messagerie-custom)

| Fichier | Nature |
|---|---|
| `models/iit_messagerie.py` | Modèles `iit.conversation` et `iit.message` |
| `views/iit_messagerie_views.xml` | Vues back-office |
| `views/portal_messagerie.xml` | Template portail messagerie |
| `controllers/main.py` | Routes `/iit/messagerie/*` |
| `static/src/css/portal_messagerie.css` | Styles de l'interface de messagerie |

### Signature électronique des conventions

| Fichier | Nature |
|---|---|
| `models/iit_convention.py` | Ajout de 6 champs Binary/Datetime + méthodes `signer_etudiant()`, `signer_entreprise()`, `signer_iit()`, `_verifier_signatures_completes()` |
| `views/iit_convention_views.xml` | Widget `signature` pour l'IIT, affichage en lecture seule des signatures étudiant/entreprise |
| `views/portal_convention_signer.xml` | Page de signature portail (canvas + statut des 3 parties) |
| `views/portal_dossier.xml` | Bouton « Signer électroniquement » dans la timeline |
| `views/portal_entreprise_stagiaires.xml` | Colonne « Convention » avec bouton « Signer » |
| `controllers/main.py` | Routes `GET/POST /iit/etudiant/convention/<id>/signer` et `GET/POST /iit/entreprise/convention/<id>/signer` |
| `static/src/js/iit_signature_pad.js` | Composant canvas HTML5 Canvas réutilisable (souris + tactile) |
| `static/src/css/portal_signature.css` | Styles de la page de signature |
| `__manifest__.py` | Déclaration du nouveau template XML, du CSS et du JS |

---

*Document élaboré par l'auteur — Juillet 2026*
