# -*- coding: utf-8 -*-

from odoo import http
from odoo.http import request
from odoo.addons.web.controllers.home import Home
from datetime import date, datetime


class IitPortalController(Home):

    # ═══════════════════════════════════════════════════════════
    #  REDIRECTION APRÈS CONNEXION
    # ═══════════════════════════════════════════════════════════

    @http.route('/web/login', type='http', auth='none',
                methods=['GET', 'POST'], sitemap=False)
    def web_login(self, redirect=None, **kw):
        response = super().web_login(redirect=redirect, **kw)

        # Après un POST de connexion réussi, rediriger vers le bon portail
        if request.httprequest.method == 'POST' and request.session.uid:
            uid = request.session.uid
            env = request.env

            # Étudiant
            etudiant = env['iit.etudiant'].sudo().search(
                [('user_id', '=', uid)], limit=1
            )
            if etudiant:
                return request.redirect('/iit/etudiant')

            # Enseignant
            enseignant = env['iit.enseignant'].sudo().search(
                [('user_id', '=', uid)], limit=1
            )
            if enseignant:
                return request.redirect('/iit/enseignant')

            # Entreprise
            entreprise = env['iit.entreprise'].sudo().search(
                [('user_id', '=', uid)], limit=1
            )
            if entreprise:
                return request.redirect('/iit/entreprise')

            # Administrateur IIT
            admin_iit = env['iit.administrateur'].sudo().search(
                [('user_id', '=', uid)], limit=1
            )
            if admin_iit:
                return request.redirect('/iit/admin')

            # Encadreur entreprise
            encadreur = env['iit.encadreur.entreprise'].sudo().search(
                [('user_id', '=', uid)], limit=1
            )
            if encadreur:
                return request.redirect('/iit/encadreur')

        return response

    # ═══════════════════════════════════════════════════════════
    #  HELPERS PRIVÉS
    # ═══════════════════════════════════════════════════════════

    def _get_etudiant(self):
        """Retourne le profil iit.etudiant de l'utilisateur connecté."""
        return request.env['iit.etudiant'].sudo().search(
            [('user_id', '=', request.env.user.id)], limit=1
        )

    def _get_stage_actif(self, etudiant):
        """Retourne le stage en cours ou le plus récent de l'étudiant."""
        if not etudiant:
            return None
        return request.env['iit.stage'].sudo().search(
            [('etudiant_id', '=', etudiant.id)],
            order='date_debut desc', limit=1
        )

    def _get_annee_active(self):
        """Retourne l'année académique active."""
        return request.env['iit.annee.academique'].sudo().search(
            [('est_active', '=', True)], limit=1
        )

    def _calcul_progression(self, stage):
        """Calcule le pourcentage d'avancement d'une période de stage."""
        if not stage or not stage.date_debut or not stage.date_fin:
            return 0
        today = date.today()
        debut = stage.date_debut
        fin = stage.date_fin
        if today <= debut:
            return 0
        if today >= fin:
            return 100
        total = (fin - debut).days
        ecoule = (today - debut).days
        return min(100, round(ecoule / total * 100)) if total > 0 else 0

    def _jours_restants(self, date_fin):
        """Nombre de jours restants avant une échéance."""
        if not date_fin:
            return 0
        delta = (date_fin - date.today()).days
        return max(0, delta)

    def _build_pager(self, url, url_args, total, page, step):
        """Construit un pager compatible avec les templates sans le module website."""
        total_pages = max(1, -(-total // step))  # division plafond

        def page_url(p):
            args = '&'.join(f'{k}={v}' for k, v in url_args.items() if v)
            return f'{url}?page={p}{"&" + args if args else ""}'

        return {
            'page':          {'url': page_url(page), 'num': page},
            'pages':         [{'url': page_url(p), 'num': p} for p in range(1, total_pages + 1)],
            'page_previous': {'url': page_url(page - 1)} if page > 1 else {'url': '#'},
            'page_next':     {'url': page_url(page + 1)} if page < total_pages else {'url': '#'},
            'total':         total,
            'step':          step,
        }

    # ═══════════════════════════════════════════════════════════
    #  PAGE D'INSCRIPTION
    # ═══════════════════════════════════════════════════════════

    @http.route('/iit/inscription', type='http', auth='public')
    def iit_register(self, **kw):
        return request.render('iit_gestion_stages.portal_register', {})

    # ═══════════════════════════════════════════════════════════
    #  ESPACE ÉTUDIANT
    # ═══════════════════════════════════════════════════════════

    @http.route('/iit/etudiant', type='http', auth='user')
    def etudiant_dashboard(self, **kw):
        """Tableau de bord de l'étudiant connecté."""
        etudiant = self._get_etudiant()
        stage = self._get_stage_actif(etudiant)
        annee = self._get_annee_active()

        # Convention, rapports, soutenance
        convention = None
        rapport_intermediaire = None
        rapport_final = None
        soutenance = None

        if stage:
            convention = request.env['iit.convention'].sudo().search(
                [('stage_id', '=', stage.id),
                 ('statut', '=', 'signee')], limit=1
            )
            rapports = request.env['iit.rapport.stage'].sudo().search(
                [('stage_id', '=', stage.id)]
            )
            for r in rapports:
                if r.type_rapport == 'intermediaire':
                    rapport_intermediaire = r
                elif r.type_rapport == 'final':
                    rapport_final = r

            soutenance = request.env['iit.soutenance'].sudo().search(
                [('stage_id', '=', stage.id)], limit=1
            )

        # Offres récentes (3 max)
        offres = request.env['iit.offre.stage'].sudo().search(
            [('statut', '=', 'ouverte')],
            order='date_publication desc', limit=3
        )

        # Notifications de l'utilisateur (5 max)
        notifications = request.env['iit.notification'].sudo().search(
            [('destinataire_id', '=', request.env.user.id)],
            order='date_creation desc', limit=5
        )

        return request.render('iit_gestion_stages.portal_etudiant_dashboard', {
            'etudiant':             etudiant,
            'stage':                stage,
            'annee_academique':     annee,
            'convention':           convention,
            'rapport_intermediaire': rapport_intermediaire,
            'rapport_final':        rapport_final,
            'soutenance':           soutenance,
            'offres':               offres,
            'notifications':        notifications,
        })

    # ─── Paramètres étudiant ──────────────────────────────────

    @http.route('/iit/etudiant/parametres', type='http', auth='user', methods=['GET', 'POST'])
    def etudiant_parametres(self, **kw):
        """Page de paramètres du profil étudiant (GET: afficher, POST: enregistrer)."""
        etudiant = self._get_etudiant()
        if not etudiant:
            return request.redirect('/web/login')

        error = None
        success = False

        if request.httprequest.method == 'POST':
            nom = kw.get('nom', '').strip()
            prenom = kw.get('prenom', '').strip()
            telephone = kw.get('telephone', '').strip()
            email = kw.get('email', '').strip()
            password = kw.get('password', '').strip()
            password_confirm = kw.get('password_confirm', '').strip()

            if not nom or not prenom:
                error = 'Le nom et le prénom sont obligatoires.'
            elif password and password != password_confirm:
                error = 'Les mots de passe ne correspondent pas.'
            else:
                vals = {
                    'nom': nom,
                    'prenom': prenom,
                    'telephone': telephone,
                }
                if email:
                    vals['email'] = email
                if password:
                    vals['password'] = password
                etudiant.sudo().write(vals)
                success = True

        return request.render('iit_gestion_stages.portal_etudiant_parametres', {
            'etudiant': etudiant,
            'success':  success,
            'error':    error,
        })

    # ─── Offres de stage ───────────────────────────────────────

    @http.route('/iit/offres', type='http', auth='public')
    def offres_liste(self, search='', domaine='', duree='', statut='', page=1, **kw):
        """Liste des offres de stage avec filtres et pagination."""
        domain = []

        if search:
            domain += ['|', '|',
                       ('titre', 'ilike', search),
                       ('entreprise_id.nom', 'ilike', search),
                       ('domaine', 'ilike', search)]
        if domaine:
            domain.append(('domaine', '=', domaine))
        if duree:
            domain.append(('duree', '=', int(duree)))
        if statut:
            domain.append(('statut', '=', statut))

        OffreStage = request.env['iit.offre.stage'].sudo()
        total = OffreStage.search_count(domain)

        # Pagination (6 offres par page)
        per_page = 6
        page = max(1, int(page))
        offset = (page - 1) * per_page
        offres = OffreStage.search(
            domain, order='date_publication desc',
            limit=per_page, offset=offset
        )

        # Construction du pager
        pager = self._build_pager(
            url='/iit/offres',
            url_args={'search': search, 'domaine': domaine,
                      'duree': duree, 'statut': statut},
            total=total,
            page=page,
            step=per_page,
        )

        return request.render('iit_gestion_stages.portal_offres', {
            'offres':  offres,
            'pager':   pager,
            'search':  search,
            'domaine': domaine,
            'duree':   duree,
            'statut':  statut,
        })

    @http.route('/iit/offres/<int:offre_id>/postuler',
                type='http', auth='user', methods=['GET', 'POST'])
    def offre_postuler(self, offre_id, **kw):
        """Page de candidature à une offre de stage."""
        offre = request.env['iit.offre.stage'].sudo().browse(offre_id)
        if not offre.exists() or offre.statut != 'ouverte':
            return request.redirect('/iit/offres')

        if request.httprequest.method == 'POST':
            etudiant = self._get_etudiant()
            if not etudiant:
                return request.redirect('/web/login')

            # Vérifier candidature existante
            existing = request.env['iit.candidature'].sudo().search([
                ('etudiant_id', '=', etudiant.id),
                ('offre_id', '=', offre_id),
            ], limit=1)
            if existing:
                return request.render('iit_gestion_stages.portal_offres_postuler', {
                    'offre': offre,
                    'error': 'Vous avez déjà postulé à cette offre.',
                })

            # Création candidature
            vals = {
                'etudiant_id':       etudiant.id,
                'offre_id':          offre_id,
                'lettre_motivation': kw.get('lettre_motivation', ''),
            }

            # Upload CV
            cv_file = request.httprequest.files.get('cv')
            if cv_file and cv_file.filename:
                import base64
                vals['cv']     = base64.b64encode(cv_file.read())
                vals['cv_nom'] = cv_file.filename

            request.env['iit.candidature'].sudo().create(vals)
            return request.redirect('/iit/etudiant')

        return request.render('iit_gestion_stages.portal_offres_postuler', {
            'offre': offre,
        })

    # ─── Mon dossier de stage ──────────────────────────────────

    @http.route('/iit/dossier', type='http', auth='user')
    def dossier_stage(self, **kw):
        """Page de suivi du dossier de stage de l'étudiant."""
        etudiant = self._get_etudiant()
        stage    = self._get_stage_actif(etudiant)
        annee    = self._get_annee_active()

        demande              = None
        convention           = None
        rapport_intermediaire = None
        rapport_final        = None
        soutenance           = None
        dossier              = None
        documents            = []

        if stage:
            demande = request.env['iit.demande.stage'].sudo().search(
                [('etudiant_id', '=', etudiant.id)],
                order='date_demande desc', limit=1
            )
            convention = request.env['iit.convention'].sudo().search(
                [('stage_id', '=', stage.id)], limit=1
            )
            rapports = request.env['iit.rapport.stage'].sudo().search(
                [('stage_id', '=', stage.id)]
            )
            for r in rapports:
                if r.type_rapport == 'intermediaire':
                    rapport_intermediaire = r
                elif r.type_rapport == 'final':
                    rapport_final = r

            soutenance = request.env['iit.soutenance'].sudo().search(
                [('stage_id', '=', stage.id)], limit=1
            )
            dossier = request.env['iit.dossier.stage'].sudo().search(
                [('stage_id', '=', stage.id)], limit=1
            )
            if dossier:
                documents = request.env['iit.document'].sudo().search(
                    [('dossier_id', '=', dossier.id)]
                )

        # Calcul progression timeline (7 étapes)
        etapes = [
            bool(demande and demande.statut == 'validee'),
            bool(convention and convention.statut == 'signee'),
            bool(stage and stage.statut in ['en_cours', 'termine', 'valide']),
            bool(rapport_intermediaire and rapport_intermediaire.statut == 'valide'),
            bool(rapport_final and rapport_final.statut == 'valide'),
            bool(soutenance and soutenance.statut == 'terminee'),
            bool(stage and stage.statut == 'valide'),
        ]
        etapes_completes = sum(etapes)
        total_etapes     = len(etapes)
        pct_progression  = round(etapes_completes / total_etapes * 100)

        # Progression temporelle de la période
        progression = self._calcul_progression(stage)

        # Notifications
        notifications = request.env['iit.notification'].sudo().search(
            [('destinataire_id', '=', request.env.user.id)],
            order='date_creation desc', limit=5
        )

        return request.render('iit_gestion_stages.portal_dossier', {
            'etudiant':              etudiant,
            'stage':                 stage,
            'annee_academique':      annee,
            'demande':               demande,
            'convention':            convention,
            'rapport_intermediaire': rapport_intermediaire,
            'rapport_final':         rapport_final,
            'soutenance':            soutenance,
            'dossier':               dossier,
            'documents':             documents,
            'notifications':         notifications,
            'etapes_completes':      etapes_completes,
            'total_etapes':          total_etapes,
            'pct_progression':       pct_progression,
            'progression':           progression,
        })

    # Téléchargement document
    @http.route('/iit/document/<int:doc_id>/download',
                type='http', auth='user')
    def document_download(self, doc_id, **kw):
        """Téléchargement d'un document du dossier."""
        doc = request.env['iit.document'].sudo().browse(doc_id)
        if not doc.exists() or not doc.fichier:
            return request.redirect('/iit/dossier')

        import base64
        content  = base64.b64decode(doc.fichier)
        filename = doc.fichier_nom or 'document.pdf'

        return request.make_response(content, headers=[
            ('Content-Type',        'application/octet-stream'),
            ('Content-Disposition', f'attachment; filename="{filename}"'),
            ('Content-Length',      len(content)),
        ])

    # ─── Dépôt du rapport de stage ─────────────────────────────

    @http.route('/iit/rapport/deposer',
                type='http', auth='user', methods=['GET', 'POST'])
    def rapport_deposer(self, **kw):
        """Page de dépôt de rapport de stage (intermédiaire ou final)."""
        etudiant = self._get_etudiant()
        if not etudiant:
            return request.redirect('/web/login')

        stage = self._get_stage_actif(etudiant)

        # Calcul jours restants avant fin de stage
        jours_restants = self._jours_restants(
            stage.date_fin if stage else None
        )

        if request.httprequest.method == 'POST':
            titre        = kw.get('titre', '').strip()
            type_rapport = kw.get('type_rapport', 'final')
            resume       = kw.get('resume', '').strip()

            # Validation
            if not titre or not resume:
                return request.render(
                    'iit_gestion_stages.portal_depot_rapport', {
                        'stage':          stage,
                        'jours_restants': jours_restants,
                        'error': 'Le titre et le résumé sont obligatoires.',
                        'values': kw,
                        'success': False,
                    }
                )

            if not stage:
                return request.render(
                    'iit_gestion_stages.portal_depot_rapport', {
                        'stage':          stage,
                        'jours_restants': jours_restants,
                        'error': "Aucun stage actif trouvé pour votre compte.",
                        'values': kw,
                        'success': False,
                    }
                )

            vals = {
                'stage_id':    stage.id,
                'titre':       titre,
                'type_rapport': type_rapport,
                'resume':      resume,
            }

            # Upload fichier rapport
            fichier = request.httprequest.files.get('fichier_rapport')
            if fichier and fichier.filename:
                import base64
                contenu = fichier.read()
                # Vérification taille (10 Mo max)
                if len(contenu) > 10 * 1024 * 1024:
                    return request.render(
                        'iit_gestion_stages.portal_depot_rapport', {
                            'stage':          stage,
                            'jours_restants': jours_restants,
                            'error': 'Le fichier dépasse la taille maximale autorisée (10 Mo).',
                            'values': kw,
                            'success': False,
                        }
                    )
                vals['fichier_rapport'] = base64.b64encode(contenu)
                vals['fichier_nom']     = fichier.filename
            else:
                return request.render(
                    'iit_gestion_stages.portal_depot_rapport', {
                        'stage':          stage,
                        'jours_restants': jours_restants,
                        'error': 'Veuillez joindre le fichier de votre rapport.',
                        'values': kw,
                        'success': False,
                    }
                )

            # Création du rapport
            request.env['iit.rapport.stage'].sudo().create(vals)

            # Notification à l'encadreur
            if stage.encadreur_academique_id and stage.encadreur_academique_id.user_id:
                request.env['iit.notification'].sudo().create({
                    'titre':           f"Nouveau rapport déposé — {etudiant.name}",
                    'message':         f"{etudiant.name} a déposé son {dict(request.env['iit.rapport.stage']._fields['type_rapport'].selection).get(type_rapport, type_rapport)} intitulé « {titre} ».",
                    'destinataire_id': stage.encadreur_academique_id.user_id.id,
                    'type_notification': 'info',
                })

            return request.render(
                'iit_gestion_stages.portal_depot_rapport', {
                    'stage':          stage,
                    'jours_restants': jours_restants,
                    'success':        True,
                    'values':         {},
                }
            )

        return request.render('iit_gestion_stages.portal_depot_rapport', {
            'stage':          stage,
            'jours_restants': jours_restants,
            'success':        False,
            'error':          None,
            'values':         {},
        })

    # ═══════════════════════════════════════════════════════════
    #  ESPACE ENSEIGNANT
    # ═══════════════════════════════════════════════════════════

    def _get_enseignant(self):
        """Retourne le profil iit.enseignant de l'utilisateur connecté."""
        return request.env['iit.enseignant'].sudo().search(
            [('user_id', '=', request.env.user.id)], limit=1
        )

    def _get_etudiants_enseignant(self, enseignant):
        """Retourne les étudiants dont l'enseignant est encadreur académique."""
        if not enseignant:
            return request.env['iit.etudiant'].sudo().browse([])
        stages = request.env['iit.stage'].sudo().search(
            [('encadreur_academique_id', '=', enseignant.id)]
        )
        etudiant_ids = stages.mapped('etudiant_id').ids
        return request.env['iit.etudiant'].sudo().browse(etudiant_ids)

    @http.route('/iit/enseignant', type='http', auth='user')
    def enseignant_dashboard(self, **kw):
        enseignant = self._get_enseignant()
        if not enseignant:
            return request.redirect('/web/login')
        annee = self._get_annee_active()
        etudiants = self._get_etudiants_enseignant(enseignant)

        # Rapports en attente de validation
        etudiant_ids = etudiants.ids
        rapports_attente = request.env['iit.rapport.stage'].sudo().search([
            ('etudiant_id', 'in', etudiant_ids),
            ('statut', 'in', ['depose', 'en_cours_correction']),
        ], order='date_depot asc', limit=5)

        nb_rapports_attente = request.env['iit.rapport.stage'].sudo().search_count([
            ('etudiant_id', 'in', etudiant_ids),
            ('statut', 'in', ['depose', 'en_cours_correction']),
        ])
        nb_rapports_valides = request.env['iit.rapport.stage'].sudo().search_count([
            ('etudiant_id', 'in', etudiant_ids),
            ('statut', '=', 'valide'),
        ])

        # Soutenances à venir
        from datetime import datetime
        soutenances = request.env['iit.soutenance'].sudo().search([
            ('etudiant_id', 'in', etudiant_ids),
            ('statut', '=', 'planifiee'),
            ('date_soutenance', '>=', datetime.now()),
        ], order='date_soutenance asc', limit=4)
        nb_soutenances = len(soutenances)

        return request.render('iit_gestion_stages.portal_enseignant_dashboard', {
            'enseignant':         enseignant,
            'etudiants':          etudiants,
            'annee':              annee,
            'rapports_attente':   rapports_attente,
            'nb_rapports_attente': nb_rapports_attente,
            'nb_rapports_valides': nb_rapports_valides,
            'soutenances':        soutenances,
            'nb_soutenances':     nb_soutenances,
        })

    @http.route('/iit/enseignant/etudiants', type='http', auth='user')
    def enseignant_etudiants(self, search='', filiere='', niveau='', statut='', page=1, **kw):
        enseignant = self._get_enseignant()
        if not enseignant:
            return request.redirect('/web/login')
        annee = self._get_annee_active()
        etudiants = self._get_etudiants_enseignant(enseignant)

        # Filtres
        if search:
            etudiants = etudiants.filtered(lambda e: search.lower() in e.name.lower())
        if filiere:
            etudiants = etudiants.filtered(lambda e: e.filiere_id and e.filiere_id.nom == filiere)
        if niveau:
            etudiants = etudiants.filtered(lambda e: e.niveau == niveau.lower())

        nb_total = len(etudiants)
        nb_en_cours = sum(1 for e in etudiants if e.stage_actif_id and e.stage_actif_id.statut == 'en_cours')
        nb_rapport_valider = sum(1 for e in etudiants if e.stage_actif_id and e.stage_actif_id.rapport_a_valider)
        nb_planifies = sum(1 for e in etudiants if e.stage_actif_id and e.stage_actif_id.statut == 'planifie')

        # Pagination
        per_page = 10
        page = max(1, int(page))
        total_etudiants = nb_total
        etudiants_page = etudiants[(page - 1) * per_page: page * per_page]
        pager = self._build_pager(
            url='/iit/enseignant/etudiants',
            url_args={'search': search, 'filiere': filiere, 'niveau': niveau, 'statut': statut},
            total=total_etudiants, page=page, step=per_page,
        )

        return request.render('iit_gestion_stages.portal_enseignant_etudiants', {
            'enseignant':       enseignant,
            'etudiants':        etudiants_page,
            'annee':            annee,
            'nb_total':         nb_total,
            'nb_en_cours':      nb_en_cours,
            'nb_rapport_valider': nb_rapport_valider,
            'nb_planifies':     nb_planifies,
            'total_etudiants':  total_etudiants,
            'pager':            pager,
            'search':           search,
            'filiere':          filiere,
            'niveau':           niveau,
            'statut':           statut,
        })

    @http.route('/iit/enseignant/rapports', type='http', auth='user')
    def enseignant_rapports(self, search='', type_rapport='', filiere='', statut='', page=1, **kw):
        enseignant = self._get_enseignant()
        if not enseignant:
            return request.redirect('/web/login')
        annee = self._get_annee_active()
        etudiants = self._get_etudiants_enseignant(enseignant)
        etudiant_ids = etudiants.ids

        domain = [('etudiant_id', 'in', etudiant_ids)]
        if search:
            domain += ['|', ('stage_id.etudiant_id.name', 'ilike', search),
                            ('stage_id.entreprise_id.nom', 'ilike', search)]
        if type_rapport:
            domain.append(('type_rapport', '=', type_rapport))
        if statut:
            domain.append(('statut', '=', statut))

        Rapport = request.env['iit.rapport.stage'].sudo()
        total_rapports = Rapport.search_count(domain)
        per_page = 10
        page = max(1, int(page))
        rapports = Rapport.search(domain, order='date_depot desc',
                                  limit=per_page, offset=(page - 1) * per_page)

        nb_attente = Rapport.search_count([('etudiant_id', 'in', etudiant_ids), ('statut', '=', 'depose')])
        nb_lecture = Rapport.search_count([('etudiant_id', 'in', etudiant_ids), ('statut', '=', 'en_cours_correction')])
        nb_valides = Rapport.search_count([('etudiant_id', 'in', etudiant_ids), ('statut', '=', 'valide')])
        nb_rejetes = Rapport.search_count([('etudiant_id', 'in', etudiant_ids), ('statut', '=', 'rejete')])

        pager = self._build_pager(
            url='/iit/enseignant/rapports',
            url_args={'search': search, 'type_rapport': type_rapport, 'filiere': filiere, 'statut': statut},
            total=total_rapports, page=page, step=per_page,
        )

        return request.render('iit_gestion_stages.portal_enseignant_rapports', {
            'enseignant':    enseignant,
            'rapports':      rapports,
            'annee':         annee,
            'nb_attente':    nb_attente,
            'nb_lecture':    nb_lecture,
            'nb_valides':    nb_valides,
            'nb_rejetes':    nb_rejetes,
            'total_rapports': total_rapports,
            'pager':         pager,
            'search':        search,
            'type_rapport':  type_rapport,
            'filiere':       filiere,
            'statut':        statut,
        })

    @http.route('/iit/enseignant/rapports/<int:rapport_id>', type='http', auth='user')
    def enseignant_rapport_detail(self, rapport_id, **kw):
        enseignant = self._get_enseignant()
        if not enseignant:
            return request.redirect('/web/login')
        rapport = request.env['iit.rapport.stage'].sudo().browse(rapport_id)
        if not rapport.exists():
            return request.redirect('/iit/enseignant/rapports')
        annee = self._get_annee_active()
        # Marquer en cours de correction si déposé
        if rapport.statut == 'depose':
            rapport.statut = 'en_cours_correction'
        return request.render('iit_gestion_stages.portal_enseignant_rapport_detail', {
            'enseignant': enseignant,
            'rapport':    rapport,
            'annee':      annee,
        })

    @http.route('/iit/enseignant/rapports/<int:rapport_id>/decider',
                type='http', auth='user', methods=['POST'])
    def enseignant_rapport_decider(self, rapport_id, **kw):
        enseignant = self._get_enseignant()
        if not enseignant:
            return request.redirect('/web/login')
        rapport = request.env['iit.rapport.stage'].sudo().browse(rapport_id)
        if not rapport.exists():
            return request.redirect('/iit/enseignant/rapports')
        decision = kw.get('decision', '')
        commentaire = kw.get('commentaire', '').strip()
        if commentaire:
            rapport.commentaires_encadreur = commentaire
        if decision == 'valide':
            rapport.statut = 'valide'
        elif decision == 'rejete':
            rapport.statut = 'rejete'
        return request.redirect('/iit/enseignant/rapports')

    # ─── Paramètres enseignant ─────────────────────────────────

    # ═══════════════════════════════════════════════════════════
    #  ESPACE ENTREPRISE
    # ═══════════════════════════════════════════════════════════

    def _get_entreprise(self):
        """Retourne le profil iit.entreprise de l'utilisateur connecté."""
        return request.env['iit.entreprise'].sudo().search(
            [('user_id', '=', request.env.user.id)], limit=1
        )

    def _get_nb_notifications_entreprise(self):
        """Nombre de notifications non lues pour l'utilisateur connecté."""
        return request.env['iit.notification'].sudo().search_count(
            [('destinataire_id', '=', request.env.user.id)]
        )

    def _format_date(self, d):
        """Formate une date en chaîne lisible."""
        if not d:
            return ''
        if isinstance(d, str):
            return d
        return d.strftime('%d/%m/%Y')

    def _date_relative(self, d):
        """Retourne une date relative (il y a X jours…)."""
        if not d:
            return ''
        if isinstance(d, str):
            try:
                d = datetime.strptime(d, '%Y-%m-%d').date()
            except ValueError:
                return d
        delta = (date.today() - d).days
        if delta == 0:
            return "Aujourd'hui"
        if delta == 1:
            return "Hier"
        if delta < 30:
            return f"Il y a {delta} jours"
        if delta < 365:
            return f"Il y a {delta // 30} mois"
        return f"Il y a {delta // 365} an(s)"

    def _candidature_initiales(self, cand):
        nom = cand.etudiant_id.name or ''
        parts = nom.split()
        if len(parts) >= 2:
            return (parts[0][:1] + parts[1][:1]).upper()
        return nom[:2].upper() if nom else 'ET'

    _AVATAR_COLORS = [
        '#4F46E5', '#0EA5E9', '#10B981', '#F59E0B',
        '#EF4444', '#8B5CF6', '#EC4899', '#14B8A6',
    ]

    def _candidature_color(self, cand):
        return self._AVATAR_COLORS[cand.id % len(self._AVATAR_COLORS)]

    def _statut_modele_vers_template(self, statut):
        """Convertit les valeurs de statut du modèle vers le template."""
        mapping = {
            'soumise': 'pending',
            'en_cours': 'reviewing',
            'acceptee': 'accepted',
            'refusee': 'refused',
            'annulee': 'refused',
        }
        return mapping.get(statut, statut)

    def _build_candidature_ctx(self, cand):
        """Construit un objet wrapper pour une candidature dans le template."""
        filiere = ''
        niveau = ''
        filiere_bg = '#E0E7FF'
        filiere_fg = '#4F46E5'
        if cand.etudiant_id:
            if cand.etudiant_id.filiere_id:
                filiere = cand.etudiant_id.filiere_id.nom
            niveau = (cand.etudiant_id.niveau or '').upper()

        class CandCtx:
            pass

        ctx = CandCtx()
        ctx.id = cand.id
        ctx.etudiant_id = cand.etudiant_id
        ctx.offre_id = cand.offre_id
        ctx.statut = self._statut_modele_vers_template(cand.statut)
        ctx.filiere = filiere
        ctx.niveau = niveau
        ctx.filiere_bg = filiere_bg
        ctx.filiere_fg = filiere_fg
        ctx.color = self._candidature_color(cand)
        ctx.initiales = self._candidature_initiales(cand)
        ctx.date_candidature_str = self._format_date(cand.date_candidature)
        ctx.date_relative = self._date_relative(cand.date_candidature)
        return ctx

    def _build_offre_ctx(self, offre):
        """Construit un objet wrapper pour une offre dans le template."""
        statut_tpl = 'active' if offre.statut == 'ouverte' else 'expired'
        domaine_labels = dict(
            request.env['iit.offre.stage'].sudo()
            ._fields['domaine'].selection
        )

        class OffreCtx:
            pass

        ctx = OffreCtx()
        ctx.id = offre.id
        ctx.titre = offre.titre
        ctx.domaine = domaine_labels.get(offre.domaine, offre.domaine or '')
        ctx.duree_mois = round((offre.duree or 0) / 4.33, 1)
        ctx.nb_candidatures = offre.nombre_candidatures
        ctx.statut = statut_tpl
        ctx.date_limite_str = self._format_date(offre.date_limite)
        return ctx

    @http.route('/iit/entreprise', type='http', auth='user')
    def entreprise_dashboard(self, **kw):
        entreprise = self._get_entreprise()
        if not entreprise:
            return request.redirect('/web/login')

        annee = self._get_annee_active()
        annee_academique = annee.libelle if annee else ''

        offres = request.env['iit.offre.stage'].sudo().search(
            [('entreprise_id', '=', entreprise.id)],
            order='date_publication desc'
        )
        nb_offres = len(offres)
        offres_recentes = [self._build_offre_ctx(o) for o in offres[:5]]

        candidatures_qs = request.env['iit.candidature'].sudo().search(
            [('entreprise_id', '=', entreprise.id)],
            order='date_candidature desc'
        )
        nb_candidatures = len(candidatures_qs)
        candidatures_recentes = [
            self._build_candidature_ctx(c) for c in candidatures_qs[:5]
        ]

        nb_stagiaires = request.env['iit.stage'].sudo().search_count(
            [('entreprise_id', '=', entreprise.id),
             ('statut', '=', 'en_cours')]
        )
        nb_conventions = request.env['iit.convention'].sudo().search_count(
            [('entreprise_id', '=', entreprise.id),
             ('statut', '=', 'signee')]
        )

        # Filières des stagiaires actifs
        stages_actifs = request.env['iit.stage'].sudo().search(
            [('entreprise_id', '=', entreprise.id), ('statut', '=', 'en_cours')]
        )
        filieres = list({
            s.etudiant_id.filiere_id.nom
            for s in stages_actifs
            if s.etudiant_id and s.etudiant_id.filiere_id
        })
        filieres_actives = ', '.join(filieres) if filieres else 'Aucune filière active'

        # Activité récente : dernières candidatures reçues
        activites = []
        for c in candidatures_qs[:6]:
            class Act:
                pass
            a = Act()
            a.bg = '#EEF2FF'
            a.fg = '#4F46E5'
            a.icon_svg = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="8" r="3.5"/><path d="M2 20a7 7 0 0 1 14 0"/></svg>'
            nom_etudiant = c.etudiant_id.name if c.etudiant_id else 'Un étudiant'
            titre_offre = c.offre_id.titre if c.offre_id else 'une offre'
            a.texte_html = f'<strong>{nom_etudiant}</strong> a postulé à <em>{titre_offre}</em>'
            a.date_relative = self._date_relative(c.date_candidature)
            activites.append(a)

        return request.render('iit_gestion_stages.portal_entreprise_dashboard', {
            'entreprise':           entreprise,
            'nb_notifications':     self._get_nb_notifications_entreprise(),
            'nb_offres':            nb_offres,
            'nb_candidatures':      nb_candidatures,
            'nb_stagiaires':        nb_stagiaires,
            'nb_conventions':       nb_conventions,
            'annee_academique':     annee_academique,
            'offres_recentes':      offres_recentes,
            'candidatures_recentes': candidatures_recentes,
            'filieres_actives':     filieres_actives,
            'activites':            activites,
        })

    @http.route('/iit/entreprise/offre', type='http', auth='user',
                methods=['GET', 'POST'])
    def entreprise_offre(self, **kw):
        entreprise = self._get_entreprise()
        if not entreprise:
            return request.redirect('/web/login')

        error = None
        success = None
        form_data = {}

        if request.httprequest.method == 'POST':
            form_data = dict(kw)
            action = kw.get('action', 'publier')
            titre = kw.get('titre', '').strip()
            domaine = kw.get('domaine', '')
            duree_str = kw.get('duree', '0')
            nombre_places_str = kw.get('nombre_postes', '1')
            date_debut = kw.get('date_debut', '')
            date_fin = kw.get('date_fin', '')
            date_limite = kw.get('date_limite', '')
            description = kw.get('description', '').strip()
            niveau = kw.get('niveau', '')
            type_stage = kw.get('type_stage', 'Présentiel')
            lieu = kw.get('lieu', '').strip()
            gratification = kw.get('gratification', 'sym')
            profil = kw.get('profil', '').strip()
            competences = kw.get('competences', '').strip()

            if not titre or not domaine or not date_limite:
                error = 'Le titre, le domaine et la date limite sont obligatoires.'
            else:
                try:
                    duree_semaines = 0
                    if date_debut and date_fin:
                        d1 = datetime.strptime(date_debut, '%Y-%m-%d').date()
                        d2 = datetime.strptime(date_fin, '%Y-%m-%d').date()
                        duree_semaines = max(1, (d2 - d1).days // 7)
                    duree_semaines = duree_semaines or int(duree_str or 4)
                    nombre_places = max(1, int(nombre_places_str or 1))

                    vals = {
                        'titre': titre,
                        'domaine': domaine,
                        'duree': duree_semaines,
                        'nombre_places': nombre_places,
                        'date_limite': date_limite,
                        'entreprise_id': entreprise.id,
                        'statut': 'ouverte' if action == 'publier' else 'fermee',
                        'type_stage': type_stage,
                        'gratification': gratification,
                    }
                    if description:
                        vals['description'] = description
                    if niveau:
                        vals['niveau'] = niveau
                    if lieu:
                        vals['lieu'] = lieu
                    if profil:
                        vals['profil'] = profil
                    if competences:
                        vals['competences'] = competences

                    request.env['iit.offre.stage'].sudo().create(vals)
                    success = "L'offre a été publiée avec succès." if action == 'publier' else "L'offre a été enregistrée en brouillon."
                    form_data = {}
                except Exception as e:
                    error = f"Erreur lors de la création : {e}"

        # Domaines disponibles pour le formulaire
        domaines_selection = request.env['iit.offre.stage'].sudo()._fields['domaine'].selection
        if callable(domaines_selection):
            domaines_selection = domaines_selection(request.env['iit.offre.stage'].sudo())

        class Dom:
            pass

        domaines = []
        for code, libelle in domaines_selection:
            d = Dom()
            d.code = code
            d.libelle = libelle
            domaines.append(d)

        return request.render('iit_gestion_stages.portal_entreprise_offre', {
            'entreprise':       entreprise,
            'nb_notifications': self._get_nb_notifications_entreprise(),
            'domaines':         domaines,
            'form_data':  form_data,
            'error':      error,
            'success':    success,
        })

    @http.route('/iit/entreprise/candidatures', type='http', auth='user')
    def entreprise_candidatures(self, tab='all', q='', offre='all',
                                statut='all', page=1, **kw):
        entreprise = self._get_entreprise()
        if not entreprise:
            return request.redirect('/web/login')

        statut_mapping = {
            'pending':   'soumise',
            'reviewing': 'en_cours',
            'accepted':  'acceptee',
            'refused':   'refusee',
        }

        domain = [('entreprise_id', '=', entreprise.id)]
        if q:
            domain += ['|', '|',
                       ('etudiant_id.nom', 'ilike', q),
                       ('etudiant_id.prenom', 'ilike', q),
                       ('offre_id.titre', 'ilike', q)]
        if offre != 'all':
            domain.append(('offre_id', '=', int(offre)))
        # Onglet actif
        tab_statut = statut_mapping.get(tab)
        if tab_statut:
            domain.append(('statut', '=', tab_statut))
        elif statut != 'all':
            ms = statut_mapping.get(statut)
            if ms:
                domain.append(('statut', '=', ms))

        Cand = request.env['iit.candidature'].sudo()
        base_domain = [('entreprise_id', '=', entreprise.id)]
        count_all      = Cand.search_count(base_domain)
        count_pending  = Cand.search_count(base_domain + [('statut', '=', 'soumise')])
        count_reviewing = Cand.search_count(base_domain + [('statut', '=', 'en_cours')])
        count_accepted = Cand.search_count(base_domain + [('statut', '=', 'acceptee')])
        count_refused  = Cand.search_count(base_domain + [('statut', 'in', ['refusee', 'annulee'])])

        per_page = 15
        page = max(1, int(page))
        total_candidatures = Cand.search_count(domain)
        cands_qs = Cand.search(domain, order='date_candidature desc',
                               limit=per_page, offset=(page - 1) * per_page)
        candidatures = [self._build_candidature_ctx(c) for c in cands_qs]

        pager = self._build_pager(
            url='/iit/entreprise/candidatures',
            url_args={'tab': tab, 'q': q, 'offre': offre, 'statut': statut},
            total=total_candidatures, page=page, step=per_page,
        )

        offres_filtres = request.env['iit.offre.stage'].sudo().search(
            [('entreprise_id', '=', entreprise.id)]
        )

        return request.render('iit_gestion_stages.portal_entreprise_candidatures', {
            'entreprise':        entreprise,
            'nb_notifications':  self._get_nb_notifications_entreprise(),
            'candidatures':      candidatures,
            'total_candidatures': total_candidatures,
            'count_all':         count_all,
            'count_pending':     count_pending,
            'count_reviewing':   count_reviewing,
            'count_accepted':    count_accepted,
            'count_refused':     count_refused,
            'tab_actif':         tab,
            'filtre_offre':      offre,
            'filtre_statut':     statut,
            'search_query':      q,
            'offres_filtres':    offres_filtres,
            'pager':             pager,
        })

    @http.route('/iit/entreprise/parametres', type='http', auth='user',
                methods=['GET', 'POST'])
    def entreprise_parametres(self, **kw):
        entreprise = self._get_entreprise()
        if not entreprise:
            return request.redirect('/web/login')

        error = None
        success = False

        if request.httprequest.method == 'POST':
            nom = kw.get('nom', '').strip()
            email = kw.get('email', '').strip()
            password = kw.get('password', '').strip()
            password_confirm = kw.get('password_confirm', '').strip()

            if not nom:
                error = 'Le nom de l\'entreprise est obligatoire.'
            elif password and password != password_confirm:
                error = 'Les mots de passe ne correspondent pas.'
            else:
                vals = {
                    'nom':             nom,
                    'secteur_activite': kw.get('secteur_activite', '').strip(),
                    'telephone':       kw.get('telephone', '').strip(),
                    'ville':           kw.get('ville', '').strip(),
                    'pays':            kw.get('pays', '').strip(),
                    'adresse':         kw.get('adresse', '').strip(),
                    'site_web':        kw.get('site_web', '').strip(),
                    'nom_contact':     kw.get('nom_contact', '').strip(),
                }
                if email:
                    vals['email'] = email
                if password:
                    vals['password'] = password
                entreprise.sudo().write(vals)
                success = True

        return request.render('iit_gestion_stages.portal_entreprise_parametres', {
            'entreprise':       entreprise,
            'nb_notifications': self._get_nb_notifications_entreprise(),
            'success':          success,
            'error':            error,
        })

    @http.route('/iit/entreprise/candidatures/<int:cand_id>/decider',
                type='http', auth='user', methods=['POST'])
    def entreprise_candidature_decider(self, cand_id, **kw):
        entreprise = self._get_entreprise()
        if not entreprise:
            return request.redirect('/web/login')

        cand = request.env['iit.candidature'].sudo().browse(cand_id)
        if not cand.exists() or cand.entreprise_id.id != entreprise.id:
            return request.redirect('/iit/entreprise/candidatures')

        decision = kw.get('decision', '')
        if decision == 'accepter':
            cand.write({'statut': 'acceptee', 'date_reponse': date.today()})
        elif decision == 'refuser':
            cand.write({'statut': 'refusee', 'date_reponse': date.today()})

        return request.redirect('/iit/entreprise/candidatures')

    # ═══════════════════════════════════════════════════════════
    #  ESPACE ENCADREUR ENTREPRISE
    # ═══════════════════════════════════════════════════════════

    def _get_encadreur_entreprise(self):
        """Retourne le profil iit.encadreur.entreprise de l'utilisateur connecté."""
        return request.env['iit.encadreur.entreprise'].sudo().search(
            [('user_id', '=', request.env.user.id)], limit=1
        )

    def _build_stagiaire_ctx(self, stage):
        """Construit un objet wrapper pour un stage dans le portail encadreur entreprise."""
        class StagiaireCtx:
            pass

        s = StagiaireCtx()
        s.id = stage.id
        s.etudiant_id = stage.etudiant_id
        s.filiere = stage.filiere_id.nom if stage.filiere_id else ''
        s.niveau = (stage.etudiant_id.niveau or '').upper() if stage.etudiant_id else ''
        s.date_debut_str = self._format_date(stage.date_debut)
        s.date_fin_str = self._format_date(stage.date_fin)
        s.date_limite_str = self._format_date(stage.date_fin)
        s.sujet_stage = stage.sujet or ''
        s.encadreur_academique_id = stage.encadreur_academique_id

        nom = stage.etudiant_id.name or '' if stage.etudiant_id else ''
        parts = nom.split()
        s.initiales = (parts[0][:1] + parts[1][:1]).upper() if len(parts) >= 2 else (nom[:2].upper() or 'ET')
        s.color = self._AVATAR_COLORS[stage.id % len(self._AVATAR_COLORS)]

        s.statut_presence = 'valide' if stage.statut in ('termine', 'valide') else 'attente'

        eval_pro = request.env['iit.evaluation'].sudo().search([
            ('stage_id', '=', stage.id),
            ('type_evaluation', '=', 'professionnelle'),
        ], limit=1)
        if eval_pro and eval_pro.statut == 'soumise':
            s.statut_eval = 'soumise'
        elif eval_pro:
            s.statut_eval = 'a_completer'
        else:
            s.statut_eval = 'non_demarre'

        return s

    @http.route('/iit/encadreur', type='http', auth='user')
    def encadreur_dashboard(self, **kw):
        encadreur = self._get_encadreur_entreprise()
        if not encadreur:
            return request.redirect('/web/login')

        annee = self._get_annee_active()
        annee_academique = annee.libelle if annee else ''

        stages = request.env['iit.stage'].sudo().search([
            ('encadreur_entreprise_id', '=', encadreur.id),
            ('statut', 'in', ('planifie', 'en_cours')),
        ])
        stagiaires = [self._build_stagiaire_ctx(s) for s in stages]
        nb_stagiaires = len(stagiaires)
        nb_evals_a_completer = sum(
            1 for s in stagiaires if s.statut_eval in ('a_completer', 'non_demarre')
        )
        evals_en_attente = [s for s in stagiaires if s.statut_eval in ('a_completer', 'non_demarre')]

        activites = []
        for stage in stages[:6]:
            class Act:
                pass
            a = Act()
            a.bg = '#EEF2FF'
            a.fg = '#4F46E5'
            a.icon_svg = (
                '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" '
                'stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
                'stroke-linejoin="round"><circle cx="9" cy="8" r="3.5"/>'
                '<path d="M2 20a7 7 0 0 1 14 0"/></svg>'
            )
            nom_etudiant = stage.etudiant_id.name if stage.etudiant_id else 'Un stagiaire'
            a.texte_html = (
                f'<strong>{nom_etudiant}</strong> — stage démarré '
                f'chez <em>{encadreur.entreprise_id.nom or ""}</em>'
            )
            a.date_relative = self._date_relative(stage.date_debut)
            activites.append(a)

        return request.render('iit_gestion_stages.portal_encadreur_dashboard', {
            'encadreur':            encadreur,
            'annee_academique':     annee_academique,
            'nb_stagiaires':        nb_stagiaires,
            'nb_evals_a_completer': nb_evals_a_completer,
            'nb_presences_mois':    nb_stagiaires,
            'nb_jours_ouvres':      22,
            'nb_messages_non_lus':  0,
            'nb_msgs_academique':   0,
            'stagiaires':           stagiaires,
            'activites':            activites,
            'evals_en_attente':     evals_en_attente,
        })

    @http.route('/iit/encadreur/stagiaire/<int:stage_id>/valider-presence',
                type='http', auth='user', methods=['POST'])
    def encadreur_valider_presence(self, stage_id, **kw):
        encadreur = self._get_encadreur_entreprise()
        if not encadreur:
            return request.redirect('/web/login')
        stage = request.env['iit.stage'].sudo().browse(stage_id)
        if stage.exists() and stage.encadreur_entreprise_id.id == encadreur.id:
            if stage.statut == 'planifie':
                stage.write({'statut': 'en_cours'})
        return request.redirect('/iit/encadreur')

    @http.route('/iit/encadreur/evaluation/<int:stage_id>', type='http', auth='user')
    def encadreur_evaluation(self, stage_id, **kw):
        encadreur = self._get_encadreur_entreprise()
        if not encadreur:
            return request.redirect('/web/login')
        stage = request.env['iit.stage'].sudo().browse(stage_id)
        if not stage.exists() or stage.encadreur_entreprise_id.id != encadreur.id:
            return request.redirect('/iit/encadreur')

        evaluation = request.env['iit.evaluation'].sudo().search([
            ('stage_id', '=', stage.id),
            ('type_evaluation', '=', 'professionnelle'),
        ], limit=1)
        if not evaluation:
            evaluation = request.env['iit.evaluation'].sudo().create({
                'stage_id': stage.id,
                'type_evaluation': 'professionnelle',
                'evaluateur_encadreur_id': encadreur.id,
                'statut': 'brouillon',
            })

        stagiaire = self._build_stagiaire_ctx(stage)

        class Crit:
            def __init__(self, label, hint, field_name):
                self.label = label
                self.hint = hint
                self.field_name = field_name

        criteres_techniques = [
            Crit('Maîtrise des outils', 'Logiciels, environnements et technologies utilisés', 'note_outils'),
            Crit('Qualité du travail', 'Précision, soin et rigueur des livrables produits', 'note_qualite'),
            Crit('Autonomie', 'Capacité à travailler sans supervision constante', 'note_autonomie'),
            Crit('Résolution de problèmes', 'Analyse et traitement des difficultés rencontrées', 'note_resolution'),
        ]
        criteres_comportementaux = [
            Crit('Ponctualité / Assiduité', 'Respect des horaires et présence régulière', 'note_ponctualite'),
            Crit('Respect des délais', 'Livraison dans les temps impartis', 'note_delais'),
            Crit('Intégration dans l\'équipe', 'Adaptation à la culture et aux collègues', 'note_integration'),
            Crit('Communication', 'Clarté à l\'oral et à l\'écrit, écoute active', 'note_communication'),
        ]

        return request.render('iit_gestion_stages.portal_encadreur_evaluation', {
            'encadreur':               encadreur,
            'stagiaire':               stagiaire,
            'evaluation':              evaluation,
            'criteres_techniques':     criteres_techniques,
            'criteres_comportementaux': criteres_comportementaux,
            'success':                 kw.get('success'),
            'error':                   kw.get('error'),
        })

    @http.route('/iit/encadreur/parametres', type='http', auth='user', methods=['GET', 'POST'])
    def encadreur_parametres(self, **kw):
        encadreur = self._get_encadreur_entreprise()
        if not encadreur:
            return request.redirect('/web/login')

        error = None
        success = False

        if request.httprequest.method == 'POST':
            nom = kw.get('nom', '').strip()
            prenom = kw.get('prenom', '').strip()
            poste = kw.get('poste', '').strip()
            email = kw.get('email', '').strip()
            password = kw.get('password', '').strip()
            password_confirm = kw.get('password_confirm', '').strip()

            if not nom or not prenom or not poste:
                error = 'Le nom, le prénom et le poste sont obligatoires.'
            elif password and password != password_confirm:
                error = 'Les mots de passe ne correspondent pas.'
            else:
                vals = {
                    'nom':       nom,
                    'prenom':    prenom,
                    'poste':     poste,
                    'telephone': kw.get('telephone', '').strip(),
                }
                if email:
                    vals['email'] = email
                if password:
                    vals['password'] = password
                encadreur.sudo().write(vals)
                success = True

        return request.render('iit_gestion_stages.portal_encadreur_parametres', {
            'encadreur': encadreur,
            'success':   success,
            'error':     error,
        })

    @http.route('/iit/encadreur/evaluation/<int:stage_id>/soumettre',
                type='http', auth='user', methods=['POST'])
    def encadreur_evaluation_soumettre(self, stage_id, **kw):
        encadreur = self._get_encadreur_entreprise()
        if not encadreur:
            return request.redirect('/web/login')
        stage = request.env['iit.stage'].sudo().browse(stage_id)
        if not stage.exists() or stage.encadreur_entreprise_id.id != encadreur.id:
            return request.redirect('/iit/encadreur')

        evaluation = request.env['iit.evaluation'].sudo().search([
            ('stage_id', '=', stage.id),
            ('type_evaluation', '=', 'professionnelle'),
        ], limit=1)
        if not evaluation:
            return request.redirect(f'/iit/encadreur/evaluation/{stage_id}')

        action = kw.get('action', 'brouillon')
        try:
            vals = {
                'note_outils':       int(kw.get('note_outils') or 0),
                'note_qualite':      int(kw.get('note_qualite') or 0),
                'note_autonomie':    int(kw.get('note_autonomie') or 0),
                'note_resolution':   int(kw.get('note_resolution') or 0),
                'note_ponctualite':  int(kw.get('note_ponctualite') or 0),
                'note_delais':       int(kw.get('note_delais') or 0),
                'note_integration':  int(kw.get('note_integration') or 0),
                'note_communication': int(kw.get('note_communication') or 0),
                'recommandation':    kw.get('recommandation') or False,
                'appreciation_texte': (kw.get('appreciation') or '').strip(),
                'statut':            'soumise' if action == 'soumettre' else 'brouillon',
            }
            evaluation.sudo().write(vals)
        except Exception:
            pass

        return request.redirect('/iit/encadreur')

    # ─── Paramètres enseignant ─────────────────────────────────

    @http.route('/iit/enseignant/parametres', type='http', auth='user', methods=['GET', 'POST'])
    def enseignant_parametres(self, **kw):
        """Page de paramètres du profil enseignant (GET: afficher, POST: enregistrer)."""
        enseignant = self._get_enseignant()
        if not enseignant:
            return request.redirect('/web/login')

        error = None
        success = False

        if request.httprequest.method == 'POST':
            nom = kw.get('nom', '').strip()
            prenom = kw.get('prenom', '').strip()
            specialite = kw.get('specialite', '').strip()
            telephone = kw.get('telephone', '').strip()
            email = kw.get('email', '').strip()
            password = kw.get('password', '').strip()
            password_confirm = kw.get('password_confirm', '').strip()

            if not nom or not prenom:
                error = 'Le nom et le prénom sont obligatoires.'
            elif password and password != password_confirm:
                error = 'Les mots de passe ne correspondent pas.'
            else:
                vals = {
                    'nom': nom,
                    'prenom': prenom,
                    'specialite': specialite,
                    'telephone': telephone,
                }
                if email:
                    vals['email'] = email
                if password:
                    vals['password'] = password
                enseignant.sudo().write(vals)
                success = True

        return request.render('iit_gestion_stages.portal_enseignant_parametres', {
            'enseignant': enseignant,
            'success':    success,
            'error':      error,
        })
