# -*- coding: utf-8 -*-

from odoo import http
from odoo.http import request
from odoo.addons.web.controllers.home import Home
from datetime import date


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
        