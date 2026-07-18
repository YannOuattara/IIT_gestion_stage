# -*- coding: utf-8 -*-

import json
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
                return request.redirect('/web')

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
            rapports = request.env['iit.memoire'].sudo().search(
                [('stage_id', '=', stage.id)]
            )
            for r in rapports:
                if r.type_memoire == 'intermediaire':
                    rapport_intermediaire = r
                elif r.type_memoire == 'final':
                    rapport_final = r

            soutenance = request.env['iit.soutenance'].sudo().search(
                [('stage_id', '=', stage.id)], limit=1
            )

        evaluation = None
        if stage:
            evaluation = request.env['iit.evaluation'].sudo().search([
                ('stage_id', '=', stage.id),
                ('type_evaluation', '=', 'professionnelle'),
                ('statut', '=', 'soumise'),
            ], limit=1)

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
            'evaluation':           evaluation,
            'offres':               offres,
            'notifications':        notifications,
            'nb_notifications':     self._get_nb_notifications(),
            'nb_messages_non_lus':  self._get_nb_messages_non_lus(request.env.user.id),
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
            'etudiant':            etudiant,
            'success':             success,
            'error':               error,
            'nb_messages_non_lus': self._get_nb_messages_non_lus(request.env.user.id),
        })

    # ─── Mes candidatures ──────────────────────────────────────

    @http.route('/iit/etudiant/candidatures', type='http', auth='user')
    def etudiant_candidatures(self, **kw):
        """Liste des candidatures de l'étudiant connecté."""
        etudiant = self._get_etudiant()
        if not etudiant:
            return request.redirect('/web/login')

        candidatures = request.env['iit.candidature'].sudo().search(
            [('etudiant_id', '=', etudiant.id)],
            order='date_candidature desc'
        )

        return request.render('iit_gestion_stages.portal_etudiant_candidatures', {
            'etudiant':            etudiant,
            'candidatures':        candidatures,
            'nb_messages_non_lus': self._get_nb_messages_non_lus(request.env.user.id),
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

        etudiant = self._get_etudiant()
        a_stage_actif = False
        if etudiant:
            a_stage_actif = bool(request.env['iit.stage'].sudo().search([
                ('etudiant_id', '=', etudiant.id),
                ('statut', 'in', ['planifie', 'en_cours']),
            ], limit=1))
        return request.render('iit_gestion_stages.portal_offres', {
            'offres':              offres,
            'pager':               pager,
            'search':              search,
            'domaine':             domaine,
            'duree':               duree,
            'statut':              statut,
            'etudiant':            etudiant,
            'a_stage_actif':       a_stage_actif,
            'nb_messages_non_lus': self._get_nb_messages_non_lus(request.env.user.id) if not request.env.user._is_public() else 0,
        })

    @http.route('/iit/offres/<int:offre_id>/postuler',
                type='http', auth='user', methods=['GET', 'POST'])
    def offre_postuler(self, offre_id, **kw):
        """Page de candidature à une offre de stage."""
        offre = request.env['iit.offre.stage'].sudo().browse(offre_id)
        if not offre.exists() or offre.statut != 'ouverte':
            return request.redirect('/iit/offres')

        etudiant = self._get_etudiant()
        if not etudiant:
            return request.redirect('/web/login')

        # Bloquer si stage actif (planifié ou en cours)
        stage_actif = request.env['iit.stage'].sudo().search([
            ('etudiant_id', '=', etudiant.id),
            ('statut', 'in', ['planifie', 'en_cours']),
        ], limit=1)
        if stage_actif:
            return request.render('iit_gestion_stages.portal_offres_postuler', {
                'offre':    offre,
                'etudiant': etudiant,
                'error':    "Vous avez un stage en cours. Vous ne pouvez postuler à de nouvelles offres qu'après la fin de votre période de stage.",
            })

        if request.httprequest.method == 'POST':
            # Vérifier candidature existante sur cette offre
            existing = request.env['iit.candidature'].sudo().search([
                ('etudiant_id', '=', etudiant.id),
                ('offre_id', '=', offre_id),
            ], limit=1)
            if existing:
                return request.render('iit_gestion_stages.portal_offres_postuler', {
                    'offre':    offre,
                    'etudiant': etudiant,
                    'error':    'Vous avez déjà postulé à cette offre.',
                })

            # Création candidature
            vals = {
                'etudiant_id': etudiant.id,
                'offre_id':    offre_id,
            }

            import base64
            # Upload lettre de motivation
            lettre_file = request.httprequest.files.get('lettre_motivation_fichier')
            if lettre_file and lettre_file.filename:
                vals['lettre_motivation_fichier'] = base64.b64encode(lettre_file.read())
                vals['lettre_motivation_nom']     = lettre_file.filename

            # Upload CV
            cv_file = request.httprequest.files.get('cv')
            if cv_file and cv_file.filename:
                vals['cv']     = base64.b64encode(cv_file.read())
                vals['cv_nom'] = cv_file.filename

            # Upload demande de stage
            demande_file = request.httprequest.files.get('demande_stage_fichier')
            if demande_file and demande_file.filename:
                vals['demande_stage_fichier'] = base64.b64encode(demande_file.read())
                vals['demande_stage_nom']     = demande_file.filename

            request.env['iit.candidature'].sudo().create(vals)
            return request.redirect('/iit/etudiant')

        return request.render('iit_gestion_stages.portal_offres_postuler', {
            'offre':    offre,
            'etudiant': etudiant,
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
        documents            = request.env['iit.document']

        if stage:
            demande = request.env['iit.demande.stage'].sudo().search(
                [('etudiant_id', '=', etudiant.id)],
                order='date_demande desc', limit=1
            )
            convention = request.env['iit.convention'].sudo().search(
                [('stage_id', '=', stage.id)], limit=1
            )
            rapports = request.env['iit.memoire'].sudo().search(
                [('stage_id', '=', stage.id)]
            )
            for r in rapports:
                if r.type_memoire == 'intermediaire':
                    rapport_intermediaire = r
                elif r.type_memoire == 'final':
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

        # Documents par type (pour alimenter la timeline)
        doc_demande               = documents.filtered(lambda d: d.type_document == 'demande_stage')[:1]
        doc_convention_doc        = documents.filtered(lambda d: d.type_document == 'convention')[:1]
        doc_rapport_inter         = documents.filtered(lambda d: d.type_document == 'rapport_intermediaire')[:1]
        doc_rapport_final_dossier = documents.filtered(lambda d: d.type_document == 'rapport_final')[:1]

        # Calcul progression timeline (7 étapes)
        # Un document déposé compte comme étape atteinte même s'il n'est pas encore validé
        etapes = [
            bool((demande and demande.statut == 'validee') or doc_demande),
            bool((convention and convention.statut == 'signee') or doc_convention_doc),
            bool(stage and stage.statut in ['en_cours', 'termine', 'valide']),
            bool((rapport_intermediaire and rapport_intermediaire.statut == 'valide') or doc_rapport_inter or rapport_intermediaire),
            bool((rapport_final and rapport_final.statut == 'valide') or doc_rapport_final_dossier or rapport_final),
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
            'doc_demande':               doc_demande,
            'doc_convention_doc':        doc_convention_doc,
            'doc_rapport_inter':         doc_rapport_inter,
            'doc_rapport_final_dossier': doc_rapport_final_dossier,
            'notifications':         notifications,
            'etapes_completes':      etapes_completes,
            'total_etapes':          total_etapes,
            'pct_progression':       pct_progression,
            'progression':           progression,
            'nb_messages_non_lus':   self._get_nb_messages_non_lus(request.env.user.id),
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

    # ─── Signature électronique convention (étudiant) ──────────

    @http.route('/iit/etudiant/convention/<int:convention_id>/signer',
                type='http', auth='user', methods=['GET', 'POST'])
    def etudiant_signer_convention(self, convention_id, **kw):
        import base64
        etudiant = self._get_etudiant()
        if not etudiant:
            return request.redirect('/web/login')

        convention = request.env['iit.convention'].sudo().browse(convention_id)
        if not convention.exists() or convention.etudiant_id.id != etudiant.id:
            return request.redirect('/iit/dossier')

        error = None
        success_msg = None
        deja_signe = bool(convention.signature_etudiant)

        if request.httprequest.method == 'POST' and not deja_signe:
            sig_data = kw.get('signature_data', '').strip()
            if not sig_data:
                error = 'Veuillez dessiner votre signature avant de valider.'
            else:
                try:
                    base64.b64decode(sig_data)
                    convention.signer_etudiant(sig_data.encode())
                    deja_signe = True
                    success_msg = 'Votre signature a bien été enregistrée. Merci !'
                except Exception:
                    error = 'Signature invalide. Veuillez réessayer.'

        return request.render('iit_gestion_stages.portal_convention_signer', {
            'convention': convention,
            'role': 'etudiant',
            'deja_signe': deja_signe,
            'error': error,
            'success_msg': success_msg,
        })

    # ─── Signature électronique convention (entreprise) ────────

    @http.route('/iit/entreprise/convention/<int:convention_id>/signer',
                type='http', auth='user', methods=['GET', 'POST'])
    def entreprise_signer_convention(self, convention_id, **kw):
        import base64
        entreprise = self._get_entreprise()
        if not entreprise:
            return request.redirect('/web/login')

        convention = request.env['iit.convention'].sudo().browse(convention_id)
        if not convention.exists() or convention.entreprise_id.id != entreprise.id:
            return request.redirect('/iit/entreprise/stagiaires')

        error = None
        success_msg = None
        deja_signe = bool(convention.signature_entreprise)

        if request.httprequest.method == 'POST' and not deja_signe:
            sig_data = kw.get('signature_data', '').strip()
            if not sig_data:
                error = 'Veuillez dessiner votre signature avant de valider.'
            else:
                try:
                    base64.b64decode(sig_data)
                    convention.signer_entreprise(sig_data.encode())
                    deja_signe = True
                    success_msg = 'Votre signature a bien été enregistrée. Merci !'
                except Exception:
                    error = 'Signature invalide. Veuillez réessayer.'

        return request.render('iit_gestion_stages.portal_convention_signer', {
            'convention': convention,
            'entreprise': entreprise,
            'role': 'entreprise',
            'deja_signe': deja_signe,
            'error': error,
            'success_msg': success_msg,
        })

    # ─── Téléchargement lettre / CV candidature ────────────────

    @http.route('/iit/candidature/<int:cand_id>/lettre/download',
                type='http', auth='user')
    def candidature_lettre_download(self, cand_id, **kw):
        cand = request.env['iit.candidature'].sudo().browse(cand_id)
        if not cand.exists() or not cand.lettre_motivation_fichier:
            return request.redirect('/iit/entreprise/candidatures')
        import base64
        content  = base64.b64decode(cand.lettre_motivation_fichier)
        filename = cand.lettre_motivation_nom or 'lettre_motivation.pdf'
        return request.make_response(content, headers=[
            ('Content-Type',        'application/octet-stream'),
            ('Content-Disposition', f'attachment; filename="{filename}"'),
            ('Content-Length',      len(content)),
        ])

    @http.route('/iit/candidature/<int:cand_id>/cv/download',
                type='http', auth='user')
    def candidature_cv_download(self, cand_id, **kw):
        cand = request.env['iit.candidature'].sudo().browse(cand_id)
        if not cand.exists() or not cand.cv:
            return request.redirect('/iit/entreprise/candidatures')
        import base64
        content  = base64.b64decode(cand.cv)
        filename = cand.cv_nom or 'cv.pdf'
        return request.make_response(content, headers=[
            ('Content-Type',        'application/octet-stream'),
            ('Content-Disposition', f'attachment; filename="{filename}"'),
            ('Content-Length',      len(content)),
        ])

    @http.route('/iit/entreprise/candidatures/<int:cand_id>/demande/download',
                type='http', auth='user')
    def entreprise_candidature_demande_download(self, cand_id, **kw):
        entreprise = self._get_entreprise()
        if not entreprise:
            return request.redirect('/web/login')
        cand = request.env['iit.candidature'].sudo().browse(cand_id)
        if not cand.exists() or cand.entreprise_id.id != entreprise.id:
            return request.redirect('/iit/entreprise/candidatures')
        if not cand.demande_stage_fichier:
            return request.redirect(f'/iit/entreprise/candidatures/{cand_id}')
        import base64
        content  = base64.b64decode(cand.demande_stage_fichier)
        filename = cand.demande_stage_nom or 'demande_stage.pdf'
        return request.make_response(content, headers=[
            ('Content-Type',        'application/octet-stream'),
            ('Content-Disposition', f'attachment; filename="{filename}"'),
            ('Content-Length',      len(content)),
        ])

    # ─── Upload document dossier ───────────────────────────────

    @http.route('/iit/dossier/document/uploader',
                type='http', auth='user', methods=['POST'])
    def dossier_document_uploader(self, **kw):
        """Upload d'un document dans le dossier de stage de l'étudiant."""
        etudiant = self._get_etudiant()
        if not etudiant:
            return request.redirect('/web/login')

        stage = self._get_stage_actif(etudiant)
        if not stage:
            return request.redirect('/iit/dossier?error=pas_de_stage')

        # Récupérer ou créer le dossier
        dossier = request.env['iit.dossier.stage'].sudo().search(
            [('stage_id', '=', stage.id)], limit=1
        )
        if not dossier:
            dossier = request.env['iit.dossier.stage'].sudo().create({
                'stage_id': stage.id,
            })

        fichier    = request.httprequest.files.get('fichier')
        type_doc   = kw.get('type_document', 'autre')
        nom_doc    = kw.get('nom', '')

        if fichier and fichier.filename:
            import base64
            data = fichier.read()
            taille_ko = len(data) // 1024

            request.env['iit.document'].sudo().create({
                'nom':           nom_doc or fichier.filename,
                'type_document': type_doc,
                'dossier_id':    dossier.id,
                'fichier':       base64.b64encode(data),
                'fichier_nom':   fichier.filename,
                'taille':        taille_ko,
            })

        return request.redirect('/iit/dossier?success=document_depose')

    # ─── Dépôt du mémoire de fin d'étude ─────────────────────────────

    @http.route('/iit/rapport/deposer',
                type='http', auth='user', methods=['GET', 'POST'])
    def rapport_deposer(self, **kw):
        """Page de dépôt de mémoire de fin d'étude (intermédiaire ou final)."""
        etudiant = self._get_etudiant()
        if not etudiant:
            return request.redirect('/web/login')

        stage = self._get_stage_actif(etudiant)
        nb_messages_non_lus = self._get_nb_messages_non_lus(request.env.user.id)

        # Calcul jours restants avant fin de stage
        jours_restants = self._jours_restants(
            stage.date_fin if stage else None
        )

        if request.httprequest.method == 'POST':
            titre        = kw.get('titre', '').strip()
            type_memoire = kw.get('type_memoire', 'final')
            resume       = kw.get('resume', '').strip()

            # Validation
            if not titre or not resume:
                return request.render(
                    'iit_gestion_stages.portal_depot_rapport', {
                        'stage':               stage,
                        'jours_restants':      jours_restants,
                        'etudiant':            etudiant,
                        'error':               'Le titre et le résumé sont obligatoires.',
                        'values':              kw,
                        'success':             False,
                        'nb_messages_non_lus': nb_messages_non_lus,
                    }
                )

            if not stage:
                return request.render(
                    'iit_gestion_stages.portal_depot_rapport', {
                        'stage':               stage,
                        'jours_restants':      jours_restants,
                        'etudiant':            etudiant,
                        'error':               "Aucun stage actif trouvé pour votre compte.",
                        'values':              kw,
                        'success':             False,
                        'nb_messages_non_lus': nb_messages_non_lus,
                    }
                )

            vals = {
                'stage_id':    stage.id,
                'titre':       titre,
                'type_memoire': type_memoire,
                'resume':      resume,
            }

            # Upload fichier rapport
            fichier = request.httprequest.files.get('fichier_memoire')
            if fichier and fichier.filename:
                import base64
                contenu = fichier.read()
                # Vérification taille (10 Mo max)
                if len(contenu) > 10 * 1024 * 1024:
                    return request.render(
                        'iit_gestion_stages.portal_depot_rapport', {
                            'stage':               stage,
                            'jours_restants':      jours_restants,
                            'etudiant':            etudiant,
                            'error':               'Le fichier dépasse la taille maximale autorisée (10 Mo).',
                            'values':              kw,
                            'success':             False,
                            'nb_messages_non_lus': nb_messages_non_lus,
                        }
                    )
                vals['fichier_memoire'] = base64.b64encode(contenu)
                vals['fichier_nom']     = fichier.filename
            else:
                return request.render(
                    'iit_gestion_stages.portal_depot_rapport', {
                        'stage':               stage,
                        'jours_restants':      jours_restants,
                        'etudiant':            etudiant,
                        'error':               'Veuillez joindre le fichier de votre rapport.',
                        'values':              kw,
                        'success':             False,
                        'nb_messages_non_lus': nb_messages_non_lus,
                    }
                )

            # Création du rapport
            request.env['iit.memoire'].sudo().create(vals)

            # Notification à l'encadreur
            if stage.encadreur_academique_id and stage.encadreur_academique_id.user_id:
                request.env['iit.notification'].sudo().create({
                    'titre':           f"Nouveau rapport déposé — {etudiant.name}",
                    'message':         f"{etudiant.name} a déposé son {dict(request.env['iit.memoire']._fields['type_memoire'].selection).get(type_memoire, type_memoire)} intitulé « {titre} ».",
                    'destinataire_id': stage.encadreur_academique_id.user_id.id,
                    'type_notification': 'info',
                })

            return request.render(
                'iit_gestion_stages.portal_depot_rapport', {
                    'stage':               stage,
                    'jours_restants':      jours_restants,
                    'etudiant':            etudiant,
                    'success':             True,
                    'values':              {},
                    'nb_messages_non_lus': nb_messages_non_lus,
                }
            )

        return request.render('iit_gestion_stages.portal_depot_rapport', {
            'stage':               stage,
            'jours_restants':      jours_restants,
            'etudiant':            etudiant,
            'success':             False,
            'error':               None,
            'values':              {},
            'nb_messages_non_lus': nb_messages_non_lus,
        })

    # ─── Demandes de stage ─────────────────────────────────────

    @http.route('/iit/etudiant/demandes', type='http', auth='user')
    def etudiant_demandes_list(self, **kw):
        """Liste des demandes de stage de l'étudiant."""
        etudiant = self._get_etudiant()
        if not etudiant:
            return request.redirect('/web/login')

        demandes = request.env['iit.demande.stage'].sudo().search(
            [('etudiant_id', '=', etudiant.id)],
            order='date_lettre desc'
        )
        return request.render('iit_gestion_stages.portal_etudiant_demandes_list', {
            'etudiant':            etudiant,
            'demandes':            demandes,
            'success_msg':         kw.get('success_msg', ''),
            'nb_messages_non_lus': self._get_nb_messages_non_lus(request.env.user.id),
        })

    @http.route('/iit/etudiant/demande/nouveau', type='http', auth='user',
                methods=['GET', 'POST'])
    def etudiant_demande_nouveau(self, **kw):
        """Créer une nouvelle demande de stage."""
        etudiant = self._get_etudiant()
        if not etudiant:
            return request.redirect('/web/login')

        error = None
        if request.httprequest.method == 'POST':
            date_lettre_str         = kw.get('date_lettre', '').strip()
            destinataire_titre      = kw.get('destinataire_titre', 'monsieur')
            destinataire_nom        = kw.get('destinataire_nom', '').strip()
            destinataire_poste      = kw.get('destinataire_poste', '').strip()
            destinataire_entreprise = kw.get('destinataire_entreprise', '').strip()

            if not date_lettre_str:
                error = 'Veuillez indiquer la date de la lettre.'
            else:
                from datetime import datetime
                from dateutil.relativedelta import relativedelta
                try:
                    date_lettre = datetime.strptime(date_lettre_str, '%Y-%m-%d').date()
                except ValueError:
                    error = 'Format de date invalide.'

                if not error:
                    # Période auto : 3 mois à partir de la date de la lettre
                    date_debut = date_lettre
                    date_fin   = date_lettre + relativedelta(months=3)
                    annee      = self._get_annee_active()
                    demande    = request.env['iit.demande.stage'].sudo().create({
                        'etudiant_id':            etudiant.id,
                        'date_lettre':            date_lettre,
                        'date_demande':           date_lettre,
                        'date_debut_prevue':      date_debut,
                        'date_fin_prevue':        date_fin,
                        'destinataire_titre':     destinataire_titre,
                        'destinataire_nom':       destinataire_nom,
                        'destinataire_poste':     destinataire_poste,
                        'destinataire_entreprise': destinataire_entreprise,
                        'ville_lettre':           'Grand-Bassam',
                        'annee_academique_id':    annee.id if annee else False,
                        'statut':                 'soumise',
                    })
                    return request.redirect(
                        f'/iit/etudiant/demande/{demande.id}?success_msg=Demande enregistrée avec succès.'
                    )

        return request.render('iit_gestion_stages.portal_etudiant_demande_form', {
            'etudiant': etudiant,
            'demande':  None,
            'error':    error,
            'success_msg': '',
        })

    @http.route('/iit/etudiant/demande/<int:demande_id>', type='http', auth='user',
                methods=['GET', 'POST'])
    def etudiant_demande_edit(self, demande_id, **kw):
        """Afficher / modifier une demande de stage existante."""
        etudiant = self._get_etudiant()
        if not etudiant:
            return request.redirect('/web/login')

        demande = request.env['iit.demande.stage'].sudo().browse(demande_id)
        if not demande.exists() or demande.etudiant_id.id != etudiant.id:
            return request.redirect('/iit/etudiant/demandes')

        error = None
        success_msg = kw.get('success_msg', '')

        if request.httprequest.method == 'POST':
            date_lettre_str         = kw.get('date_lettre', '').strip()
            destinataire_titre      = kw.get('destinataire_titre', 'monsieur')
            destinataire_nom        = kw.get('destinataire_nom', '').strip()
            destinataire_poste      = kw.get('destinataire_poste', '').strip()
            destinataire_entreprise = kw.get('destinataire_entreprise', '').strip()

            if not date_lettre_str:
                error = 'Veuillez indiquer la date de la lettre.'
            else:
                from datetime import datetime
                from dateutil.relativedelta import relativedelta
                try:
                    date_lettre = datetime.strptime(date_lettre_str, '%Y-%m-%d').date()
                except ValueError:
                    error = 'Format de date invalide.'

                if not error:
                    date_debut = date_lettre
                    date_fin   = date_lettre + relativedelta(months=3)
                    demande.sudo().write({
                        'date_lettre':            date_lettre,
                        'date_demande':           date_lettre,
                        'date_debut_prevue':      date_debut,
                        'date_fin_prevue':        date_fin,
                        'destinataire_titre':     destinataire_titre,
                        'destinataire_nom':       destinataire_nom,
                        'destinataire_poste':     destinataire_poste,
                        'destinataire_entreprise': destinataire_entreprise,
                    })
                    success_msg = 'Demande mise à jour avec succès.'

        return request.render('iit_gestion_stages.portal_etudiant_demande_form', {
            'etudiant':    etudiant,
            'demande':     demande,
            'error':       error,
            'success_msg': success_msg,
        })

    @http.route('/iit/etudiant/demande/<int:demande_id>/pdf', type='http', auth='user')
    def etudiant_demande_pdf(self, demande_id, **kw):
        """Téléchargement PDF de la demande de stage."""
        etudiant = self._get_etudiant()
        if not etudiant:
            return request.redirect('/web/login')

        demande = request.env['iit.demande.stage'].sudo().browse(demande_id)
        if not demande.exists() or demande.etudiant_id.id != etudiant.id:
            return request.redirect('/iit/etudiant/demandes')

        if not demande.signature_admin or not demande.date_signature:
            return request.redirect(
                f'/iit/etudiant/demande/{demande_id}'
                '?error=Ce document n\'est pas encore signé par l\'administration.'
            )

        pdf_content, _ = request.env['ir.actions.report'].sudo()._render_qweb_pdf(
            'iit_gestion_stages.report_demande_stage_document',
            res_ids=[demande_id]
        )
        filename = f"Demande_Stage_{demande.reference}.pdf"
        return request.make_response(pdf_content, headers=[
            ('Content-Type',        'application/pdf'),
            ('Content-Disposition', f'attachment; filename="{filename}"'),
            ('Content-Length',      len(pdf_content)),
        ])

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
        rapports_attente = request.env['iit.memoire'].sudo().search([
            ('etudiant_id', 'in', etudiant_ids),
            ('statut', 'in', ['depose', 'en_cours_correction']),
        ], order='date_depot asc', limit=5)

        nb_rapports_attente = request.env['iit.memoire'].sudo().search_count([
            ('etudiant_id', 'in', etudiant_ids),
            ('statut', 'in', ['depose', 'en_cours_correction']),
        ])
        nb_rapports_valides = request.env['iit.memoire'].sudo().search_count([
            ('etudiant_id', 'in', etudiant_ids),
            ('statut', '=', 'valide'),
        ])

        # Soutenances à venir (où l'enseignant est président ou membre du jury)
        from datetime import datetime
        soutenances = request.env['iit.soutenance'].sudo().search([
            '|',
            ('jury_id.president_id', '=', enseignant.id),
            ('jury_id.membre_ids', 'in', [enseignant.id]),
            ('statut', '=', 'planifiee'),
            ('date_soutenance', '>=', datetime.now()),
        ], order='date_soutenance asc', limit=4)
        nb_soutenances = len(soutenances)

        return request.render('iit_gestion_stages.portal_enseignant_dashboard', {
            'enseignant':          enseignant,
            'etudiants':           etudiants,
            'annee':               annee,
            'rapports_attente':    rapports_attente,
            'nb_rapports_attente': nb_rapports_attente,
            'nb_rapports_valides': nb_rapports_valides,
            'soutenances':         soutenances,
            'nb_soutenances':      nb_soutenances,
            'nb_notifications':    self._get_nb_notifications(),
            'nb_messages_non_lus': self._get_nb_messages_non_lus(request.env.user.id),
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
        nb_memoire_valider = sum(1 for e in etudiants if e.stage_actif_id and e.stage_actif_id.memoire_a_valider)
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
            'nb_memoire_valider': nb_memoire_valider,
            'nb_planifies':     nb_planifies,
            'total_etudiants':  total_etudiants,
            'pager':            pager,
            'search':           search,
            'filiere':          filiere,
            'niveau':           niveau,
            'statut':           statut,
        })

    @http.route('/iit/enseignant/etudiants/<int:etudiant_id>', type='http', auth='user')
    def enseignant_etudiant_detail(self, etudiant_id, **kw):
        """Dossier complet d'un étudiant (lecture seule) pour l'enseignant."""
        enseignant = self._get_enseignant()
        if not enseignant:
            return request.redirect('/web/login')

        # Vérifier que cet étudiant est bien suivi par cet enseignant
        etudiants = self._get_etudiants_enseignant(enseignant)
        etudiant = etudiants.filtered(lambda e: e.id == etudiant_id)
        if not etudiant:
            return request.redirect('/iit/enseignant/etudiants')
        etudiant = etudiant[0]

        stage = request.env['iit.stage'].sudo().search(
            [('etudiant_id', '=', etudiant.id)],
            order='date_debut desc', limit=1
        )

        dossier = None
        documents = request.env['iit.document']
        if stage:
            dossier = request.env['iit.dossier.stage'].sudo().search(
                [('stage_id', '=', stage.id)], limit=1
            )
            if dossier:
                documents = dossier.document_ids

        rapports = request.env['iit.memoire'].sudo()
        if stage:
            rapports = rapports.search(
                [('stage_id', '=', stage.id)],
                order='date_depot desc'
            )

        evaluation = None
        if stage:
            evaluation = request.env['iit.evaluation'].sudo().search([
                ('stage_id', '=', stage.id),
                ('type_evaluation', '=', 'professionnelle'),
                ('statut', '=', 'soumise'),
            ], limit=1)

        return request.render('iit_gestion_stages.portal_enseignant_etudiant_detail', {
            'enseignant':  enseignant,
            'etudiant':    etudiant,
            'stage':       stage,
            'dossier':     dossier,
            'documents':   documents,
            'rapports':    rapports,
            'evaluation':  evaluation,
        })

    @http.route('/iit/enseignant/rapport/<int:rapport_id>/download', type='http', auth='user')
    def enseignant_rapport_download(self, rapport_id, **kw):
        """Téléchargement du fichier rapport par l'enseignant."""
        enseignant = self._get_enseignant()
        if not enseignant:
            return request.redirect('/web/login')
        rapport = request.env['iit.memoire'].sudo().browse(rapport_id)
        if not rapport.exists() or not rapport.fichier_memoire:
            return request.redirect('/iit/enseignant/rapports')
        import base64
        content = base64.b64decode(rapport.fichier_memoire)
        filename = rapport.fichier_nom or 'rapport.pdf'
        return request.make_response(content, headers=[
            ('Content-Type', 'application/octet-stream'),
            ('Content-Disposition', f'attachment; filename="{filename}"'),
        ])

    @http.route('/iit/enseignant/rapports', type='http', auth='user')
    def enseignant_rapports(self, search='', type_memoire='', filiere='', statut='', page=1, **kw):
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
        if type_memoire:
            domain.append(('type_memoire', '=', type_memoire))
        if statut:
            domain.append(('statut', '=', statut))

        Rapport = request.env['iit.memoire'].sudo()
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
            url_args={'search': search, 'type_memoire': type_memoire, 'filiere': filiere, 'statut': statut},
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
            'type_memoire':  type_memoire,
            'filiere':       filiere,
            'statut':        statut,
        })

    @http.route('/iit/enseignant/rapports/<int:rapport_id>', type='http', auth='user')
    def enseignant_rapport_detail(self, rapport_id, **kw):
        enseignant = self._get_enseignant()
        if not enseignant:
            return request.redirect('/web/login')
        rapport = request.env['iit.memoire'].sudo().browse(rapport_id)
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
        rapport = request.env['iit.memoire'].sudo().browse(rapport_id)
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

    def _get_nb_notifications(self):
        """Nombre de notifications non lues pour l'utilisateur connecté."""
        return request.env['iit.notification'].sudo().search_count([
            ('destinataire_id', '=', request.env.user.id),
            ('est_lue', '=', False),
        ])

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
        ctx.statut_modele = offre.statut
        ctx.profil = offre.profil or ''
        ctx.competences = offre.competences or ''
        ctx.description = offre.description or ''
        ctx.lieu = offre.lieu or ''
        ctx.type_stage = offre.type_stage or ''
        ctx.niveau = offre.niveau or ''
        ctx.nombre_places = offre.nombre_places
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
             ('statut', 'in', ['planifie', 'en_cours'])]
        )
        nb_conventions = request.env['iit.convention'].sudo().search_count(
            [('entreprise_id', '=', entreprise.id),
             ('statut', '=', 'signee')]
        )

        # Filières des stagiaires actifs
        stages_actifs = request.env['iit.stage'].sudo().search(
            [('entreprise_id', '=', entreprise.id), ('statut', 'in', ['planifie', 'en_cours'])]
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
            'nb_messages_non_lus':  self._get_nb_messages_non_lus(request.env.user.id),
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

    @http.route('/iit/entreprise/offres', type='http', auth='user')
    def entreprise_offres_list(self, **kw):
        """Liste des offres publiées par l'entreprise connectée."""
        entreprise = self._get_entreprise()
        if not entreprise:
            return request.redirect('/web/login')

        offres_qs = request.env['iit.offre.stage'].sudo().search(
            [('entreprise_id', '=', entreprise.id)],
            order='date_publication desc'
        )
        offres = [self._build_offre_ctx(o) for o in offres_qs]
        nb_ouvertes = sum(1 for o in offres_qs if o.statut == 'ouverte')
        nb_fermees  = sum(1 for o in offres_qs if o.statut != 'ouverte')

        return request.render('iit_gestion_stages.portal_entreprise_offres_list', {
            'entreprise':       entreprise,
            'nb_notifications': self._get_nb_notifications_entreprise(),
            'offres':           offres,
            'nb_offres':        len(offres_qs),
            'nb_ouvertes':      nb_ouvertes,
            'nb_fermees':       nb_fermees,
            'success':          kw.get('success'),
            'error':            kw.get('error'),
        })

    @http.route('/iit/entreprise/offre/<int:offre_id>/action',
                type='http', auth='user', methods=['POST'])
    def entreprise_offre_action(self, offre_id, **kw):
        """Fermer, rouvrir ou supprimer une offre de stage."""
        entreprise = self._get_entreprise()
        if not entreprise:
            return request.redirect('/web/login')
        offre = request.env['iit.offre.stage'].sudo().browse(offre_id)
        if not offre.exists() or offre.entreprise_id.id != entreprise.id:
            return request.redirect('/iit/entreprise/offres')
        action = kw.get('action', '')
        if action == 'fermer':
            offre.write({'statut': 'fermee'})
        elif action == 'publier':
            offre.write({'statut': 'ouverte'})
        elif action == 'supprimer':
            # Bloquer si des candidatures existent
            nb_cand = request.env['iit.candidature'].sudo().search_count(
                [('offre_id', '=', offre_id)]
            )
            if nb_cand:
                return request.redirect(
                    f'/iit/entreprise/offres?error=suppression_impossible'
                )
            offre.sudo().unlink()
        return request.redirect('/iit/entreprise/offres')

    @http.route('/iit/entreprise/offre/<int:offre_id>/modifier',
                type='http', auth='user', methods=['GET', 'POST'])
    def entreprise_offre_modifier(self, offre_id, **kw):
        """Voir et modifier une offre de stage existante."""
        entreprise = self._get_entreprise()
        if not entreprise:
            return request.redirect('/web/login')
        offre = request.env['iit.offre.stage'].sudo().browse(offre_id)
        if not offre.exists() or offre.entreprise_id.id != entreprise.id:
            return request.redirect('/iit/entreprise/offres')

        error = None
        success = None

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

        if request.httprequest.method == 'POST':
            titre       = kw.get('titre', '').strip()
            domaine     = kw.get('domaine', '')
            date_limite = kw.get('date_limite', '')
            description = kw.get('description', '').strip()
            niveau      = kw.get('niveau', '')
            type_stage  = kw.get('type_stage', 'Présentiel')
            lieu        = kw.get('lieu', '').strip()
            gratification = kw.get('gratification', 'sym')
            profil      = kw.get('profil', '').strip()
            competences = kw.get('competences', '').strip()
            nombre_places_str = kw.get('nombre_postes', '1')
            duree_str   = kw.get('duree', str(offre.duree or 8))
            action      = kw.get('action', 'enregistrer')

            if not titre or not domaine or not date_limite:
                error = 'Le titre, le domaine et la date limite sont obligatoires.'
            else:
                try:
                    duree_semaines = max(1, int(duree_str or offre.duree or 8))

                    vals = {
                        'titre':         titre,
                        'domaine':       domaine,
                        'duree':         duree_semaines,
                        'nombre_places': max(1, int(nombre_places_str or 1)),
                        'date_limite':   date_limite,
                        'type_stage':    type_stage,
                        'gratification': gratification,
                        'lieu':          lieu,
                        'profil':        profil,
                        'competences':   competences,
                        'description':   description,
                        'niveau':        niveau,
                        'statut': 'ouverte' if action == 'publier' else offre.statut,
                    }
                    offre.sudo().write(vals)
                    # Recharger l'offre après écriture
                    offre = request.env['iit.offre.stage'].sudo().browse(offre_id)
                    success = "Offre mise à jour avec succès."
                except Exception as e:
                    error = f"Erreur lors de la mise à jour : {e}"

        return request.render('iit_gestion_stages.portal_entreprise_offre_modifier', {
            'entreprise':       entreprise,
            'nb_notifications': self._get_nb_notifications_entreprise(),
            'offre':            offre,
            'domaines':         domaines,
            'error':            error,
            'success':          success,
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

    @http.route('/iit/entreprise/candidatures/<int:cand_id>',
                type='http', auth='user')
    def entreprise_candidature_detail(self, cand_id, **kw):
        """Page de détail d'une candidature avec formulaire d'acceptation."""
        entreprise = self._get_entreprise()
        if not entreprise:
            return request.redirect('/web/login')
        cand = request.env['iit.candidature'].sudo().browse(cand_id)
        if not cand.exists() or cand.entreprise_id.id != entreprise.id:
            return request.redirect('/iit/entreprise/candidatures')

        # Mapping erreur lisible
        error_msgs = {
            'dates_requises':  'Les dates de début et de fin de stage sont obligatoires.',
            'dates_invalides': 'La date de fin doit être postérieure à la date de début.',
            'stage_existe':    'Un stage existe déjà pour cet étudiant sur cette période.',
        }
        error = error_msgs.get(kw.get('error', ''), kw.get('error', '') or None)
        success = kw.get('success')

        cand_ctx = self._build_candidature_ctx(cand)
        return request.render('iit_gestion_stages.portal_entreprise_candidature_detail', {
            'entreprise':       entreprise,
            'nb_notifications': self._get_nb_notifications_entreprise(),
            'cand':             cand,
            'cand_ctx':         cand_ctx,
            'error':            error,
            'success':          success,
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

        encadreurs = request.env['iit.encadreur.entreprise'].sudo().search(
            [('entreprise_id', '=', entreprise.id)], order='nom asc'
        )
        return request.render('iit_gestion_stages.portal_entreprise_parametres', {
            'entreprise':       entreprise,
            'nb_notifications': self._get_nb_notifications_entreprise(),
            'success':          success,
            'error':            error,
            'encadreurs':       encadreurs,
        })

    @http.route('/iit/entreprise/encadreur/creer', type='http', auth='user', methods=['POST'])
    def entreprise_encadreur_creer(self, **kw):
        """Crée un nouvel encadreur entreprise depuis le portail."""
        entreprise = self._get_entreprise()
        if not entreprise:
            return request.redirect('/web/login')
        nom     = kw.get('enc_nom', '').strip()
        prenom  = kw.get('enc_prenom', '').strip()
        poste   = kw.get('enc_poste', '').strip()
        email   = kw.get('enc_email', '').strip()
        tel     = kw.get('enc_telephone', '').strip()
        pwd     = kw.get('enc_password', '').strip()
        if nom and prenom and poste:
            vals = {
                'nom':          nom,
                'prenom':       prenom,
                'poste':        poste,
                'telephone':    tel,
                'entreprise_id': entreprise.id,
            }
            if email:
                vals['email'] = email
            if pwd:
                vals['password'] = pwd
            request.env['iit.encadreur.entreprise'].sudo().create(vals)
        return request.redirect('/iit/entreprise/parametres?success=encadreur_cree')

    @http.route('/iit/entreprise/encadreur/<int:enc_id>/supprimer',
                type='http', auth='user', methods=['POST'])
    def entreprise_encadreur_supprimer(self, enc_id, **kw):
        """Supprime un encadreur entreprise."""
        entreprise = self._get_entreprise()
        if not entreprise:
            return request.redirect('/web/login')
        enc = request.env['iit.encadreur.entreprise'].sudo().browse(enc_id)
        if enc.exists() and enc.entreprise_id.id == entreprise.id:
            # Vérifier qu'aucun stage actif ne lui est affecté
            nb_stages = request.env['iit.stage'].sudo().search_count([
                ('encadreur_entreprise_id', '=', enc_id),
                ('statut', 'in', ['planifie', 'en_cours']),
            ])
            if not nb_stages:
                enc.sudo().unlink()
        return request.redirect('/iit/entreprise/parametres')

    @http.route('/iit/entreprise/stagiaires', type='http', auth='user')
    def entreprise_stagiaires(self, **kw):
        """Page de gestion des stagiaires en cours et affectation d'encadreurs."""
        entreprise = self._get_entreprise()
        if not entreprise:
            return request.redirect('/web/login')

        stages = request.env['iit.stage'].sudo().search(
            [('entreprise_id', '=', entreprise.id)],
            order='date_debut desc'
        )
        encadreurs = request.env['iit.encadreur.entreprise'].sudo().search(
            [('entreprise_id', '=', entreprise.id), ('actif', '=', True)],
            order='nom asc'
        )

        # Conventions liées à ces stages (pour bouton signature)
        conventions_par_stage = {}
        if stages:
            conventions = request.env['iit.convention'].sudo().search(
                [('stage_id', 'in', stages.ids)]
            )
            for conv in conventions:
                conventions_par_stage[conv.stage_id.id] = conv

        success = kw.get('success')
        error   = kw.get('error')
        if error == 'non_autorise':
            error = "Vous ne pouvez pas modifier ce stage."

        return request.render('iit_gestion_stages.portal_entreprise_stagiaires', {
            'entreprise':             entreprise,
            'nb_notifications':       self._get_nb_notifications_entreprise(),
            'stages':                 stages,
            'encadreurs':             encadreurs,
            'conventions_par_stage':  conventions_par_stage,
            'success':                success,
            'error':                  error,
        })

    @http.route('/iit/entreprise/stage/<int:stage_id>/affecter',
                type='http', auth='user', methods=['POST'])
    def entreprise_stage_affecter(self, stage_id, **kw):
        """Affecte un encadreur entreprise à un stage."""
        entreprise = self._get_entreprise()
        if not entreprise:
            return request.redirect('/web/login')
        stage = request.env['iit.stage'].sudo().browse(stage_id)
        if not stage.exists() or stage.entreprise_id.id != entreprise.id:
            return request.redirect('/iit/entreprise/stagiaires?error=non_autorise')
        enc_id_str = kw.get('encadreur_id', '')
        enc_id = int(enc_id_str) if enc_id_str and enc_id_str.isdigit() else False
        stage.sudo().write({'encadreur_entreprise_id': enc_id or False})
        return request.redirect('/iit/entreprise/stagiaires?success=affecte')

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
            date_debut_str = kw.get('date_debut', '').strip()
            date_fin_str   = kw.get('date_fin', '').strip()

            # Validation des dates
            if not date_debut_str or not date_fin_str:
                return request.redirect(
                    f'/iit/entreprise/candidatures/{cand_id}?error=dates_requises'
                )
            try:
                from datetime import datetime as dt
                d1 = dt.strptime(date_debut_str, '%Y-%m-%d').date()
                d2 = dt.strptime(date_fin_str,   '%Y-%m-%d').date()
                if d2 <= d1:
                    return request.redirect(
                        f'/iit/entreprise/candidatures/{cand_id}?error=dates_invalides'
                    )
            except ValueError:
                return request.redirect(
                    f'/iit/entreprise/candidatures/{cand_id}?error=dates_invalides'
                )

            # Accepter la candidature
            cand.write({'statut': 'acceptee', 'date_reponse': date.today()})

            # ── Créer le stage ────────────────────────────────────────────
            annee = self._get_annee_active()
            sujet = cand.offre_id.titre if cand.offre_id else 'Stage'
            stage = request.env['iit.stage'].sudo().create({
                'sujet':               sujet,
                'etudiant_id':         cand.etudiant_id.id,
                'entreprise_id':       entreprise.id,
                'annee_academique_id': annee.id if annee else False,
                'date_debut':          date_debut_str,
                'date_fin':            date_fin_str,
                'statut':              'planifie',
            })

            # ── Créer le dossier de stage ─────────────────────────────────
            request.env['iit.dossier.stage'].sudo().create({
                'stage_id': stage.id,
                'statut':   'incomplet',
            })

            # ── Notifier l'étudiant ───────────────────────────────────────
            if cand.etudiant_id and cand.etudiant_id.user_id:
                request.env['iit.notification'].sudo().create({
                    'titre':             f"Candidature acceptée — {sujet}",
                    'message':           (
                        f"Votre candidature pour le poste « {sujet} » "
                        f"chez {entreprise.nom} a été acceptée. "
                        f"Votre stage débutera le {self._format_date(d1)}."
                    ),
                    'destinataire_id':   cand.etudiant_id.user_id.id,
                    'type_notification': 'succes',
                })

        elif decision == 'refuser':
            cand.write({'statut': 'refusee', 'date_reponse': date.today()})

            # ── Notifier l'étudiant ───────────────────────────────────────
            if cand.etudiant_id and cand.etudiant_id.user_id:
                titre_offre = cand.offre_id.titre if cand.offre_id else 'stage'
                request.env['iit.notification'].sudo().create({
                    'titre':             f"Candidature non retenue — {titre_offre}",
                    'message':           (
                        f"Votre candidature pour le poste « {titre_offre} » "
                        f"chez {entreprise.nom} n'a pas été retenue."
                    ),
                    'destinataire_id':   cand.etudiant_id.user_id.id,
                    'type_notification': 'avertissement',
                })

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
            'nb_messages_non_lus':  self._get_nb_messages_non_lus(request.env.user.id),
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

    # ═══════════════════════════════════════════════════════════
    #  PLANNING SOUTENANCES — ENSEIGNANT
    # ═══════════════════════════════════════════════════════════

    @http.route('/iit/enseignant/soutenances', type='http', auth='user')
    def enseignant_soutenances(self, **kw):
        """Planning complet des soutenances où l'enseignant est dans le jury."""
        enseignant = self._get_enseignant()
        if not enseignant:
            return request.redirect('/web/login')
        annee = self._get_annee_active()
        from datetime import datetime
        soutenances_a_venir = request.env['iit.soutenance'].sudo().search([
            '|',
            ('jury_id.president_id', '=', enseignant.id),
            ('jury_id.membre_ids', 'in', [enseignant.id]),
            ('statut', 'in', ['planifiee', 'en_cours']),
            ('date_soutenance', '>=', datetime.now()),
        ], order='date_soutenance asc')
        soutenances_passees = request.env['iit.soutenance'].sudo().search([
            '|',
            ('jury_id.president_id', '=', enseignant.id),
            ('jury_id.membre_ids', 'in', [enseignant.id]),
            ('statut', 'in', ['terminee', 'annulee', 'reportee']),
        ], order='date_soutenance desc', limit=10)
        nb_notifications = self._get_nb_notifications()
        return request.render('iit_gestion_stages.portal_enseignant_soutenances', {
            'enseignant':          enseignant,
            'annee':               annee,
            'soutenances_a_venir': soutenances_a_venir,
            'soutenances_passees': soutenances_passees,
            'nb_notifications':    nb_notifications,
        })

    # ═══════════════════════════════════════════════════════════
    #  NOTIFICATIONS — ROUTES COMMUNES
    # ═══════════════════════════════════════════════════════════

    @http.route('/iit/notifications/data', type='http', auth='user', methods=['GET'], csrf=False)
    def notifications_data_json(self, **kw):
        """Retourne les notifications de l'utilisateur en JSON (pour le dropdown)."""
        uid = request.env.user.id
        notifs = request.env['iit.notification'].sudo().search(
            [('destinataire_id', '=', uid)],
            order='date_creation desc', limit=15
        )
        result = []
        for n in notifs:
            result.append({
                'id': n.id,
                'titre': n.titre or '',
                'message': n.message or '',
                'type': n.type_notification or 'info',
                'date': n.date_creation.strftime('%d/%m à %H:%M') if n.date_creation else '',
                'est_lue': n.est_lue,
            })
        headers = [('Content-Type', 'application/json')]
        return request.make_response(json.dumps({'notifications': result}), headers=headers)

    @http.route('/iit/notifications/<int:notif_id>/lire', type='http', auth='user', methods=['POST'])
    def notification_marquer_lue(self, notif_id, redirect_url='/', **kw):
        """Marque une notification comme lue et redirige."""
        notif = request.env['iit.notification'].sudo().browse(notif_id)
        if notif.exists() and notif.destinataire_id.id == request.env.user.id:
            notif.marquer_lue()
        return request.redirect(redirect_url or '/')

    @http.route('/iit/notifications/tout-lire', type='http', auth='user', methods=['POST'])
    def notifications_tout_lire(self, redirect_url='/', **kw):
        """Marque toutes les notifications de l'utilisateur comme lues."""
        request.env['iit.notification'].sudo().search([
            ('destinataire_id', '=', request.env.user.id),
            ('est_lue', '=', False),
        ]).write({'est_lue': True})
        return request.redirect(redirect_url or '/')

    # ═══════════════════════════════════════════════════════════
    #  NOTIFICATIONS — ÉTUDIANT
    # ═══════════════════════════════════════════════════════════

    @http.route('/iit/etudiant/notifications', type='http', auth='user')
    def etudiant_notifications(self, **kw):
        etudiant = self._get_etudiant()
        if not etudiant:
            return request.redirect('/web/login')
        notifications = request.env['iit.notification'].sudo().search([
            ('destinataire_id', '=', request.env.user.id),
        ], order='date_creation desc')
        nb_non_lues = sum(1 for n in notifications if not n.est_lue)
        return request.render('iit_gestion_stages.portal_notifications_etudiant', {
            'etudiant':      etudiant,
            'notifications': notifications,
            'nb_non_lues':   nb_non_lues,
        })

    # ═══════════════════════════════════════════════════════════
    #  NOTIFICATIONS — ENSEIGNANT
    # ═══════════════════════════════════════════════════════════

    @http.route('/iit/enseignant/notifications', type='http', auth='user')
    def enseignant_notifications(self, **kw):
        enseignant = self._get_enseignant()
        if not enseignant:
            return request.redirect('/web/login')
        notifications = request.env['iit.notification'].sudo().search([
            ('destinataire_id', '=', request.env.user.id),
        ], order='date_creation desc')
        nb_non_lues = sum(1 for n in notifications if not n.est_lue)
        return request.render('iit_gestion_stages.portal_notifications_enseignant', {
            'enseignant':    enseignant,
            'notifications': notifications,
            'nb_non_lues':   nb_non_lues,
        })

    # ═══════════════════════════════════════════════════════════
    #  NOTIFICATIONS — ENTREPRISE
    # ═══════════════════════════════════════════════════════════

    @http.route('/iit/entreprise/notifications', type='http', auth='user')
    def entreprise_notifications(self, **kw):
        entreprise = self._get_entreprise()
        if not entreprise:
            return request.redirect('/web/login')
        notifications = request.env['iit.notification'].sudo().search([
            ('destinataire_id', '=', request.env.user.id),
        ], order='date_creation desc')
        nb_non_lues = sum(1 for n in notifications if not n.est_lue)
        return request.render('iit_gestion_stages.portal_notifications_entreprise', {
            'entreprise':    entreprise,
            'notifications': notifications,
            'nb_non_lues':   nb_non_lues,
        })

    # ═══════════════════════════════════════════════════════════
    #  NOTIFICATIONS — ENCADREUR ENTREPRISE
    # ═══════════════════════════════════════════════════════════

    @http.route('/iit/encadreur/notifications', type='http', auth='user')
    def encadreur_notifications(self, **kw):
        encadreur = self._get_encadreur_entreprise()
        if not encadreur:
            return request.redirect('/web/login')
        notifications = request.env['iit.notification'].sudo().search([
            ('destinataire_id', '=', request.env.user.id),
        ], order='date_creation desc')
        nb_non_lues = sum(1 for n in notifications if not n.est_lue)
        return request.render('iit_gestion_stages.portal_notifications_encadreur', {
            'encadreur':     encadreur,
            'notifications': notifications,
            'nb_non_lues':   nb_non_lues,
        })

    # ═══════════════════════════════════════════════════════════
    #  MESSAGERIE — HELPERS PARTAGÉS
    # ═══════════════════════════════════════════════════════════

    def _get_conversations_pour(self, user_id):
        """Conversations où l'utilisateur est participant (ouvertes + fermées)."""
        return request.env['iit.conversation'].sudo().search([
            ('participants_ids', 'in', [user_id]),
        ])

    def _get_nb_messages_non_lus(self, user_id):
        """Nombre total de messages non lus pour un utilisateur."""
        convs = request.env['iit.conversation'].sudo().search([
            ('participants_ids', 'in', [user_id]),
        ])
        total = 0
        for conv in convs:
            total += len(conv.message_ids.filtered(
                lambda m: user_id not in m.lu_par_ids.ids
                and m.expediteur_id.id != user_id
            ))
        return total

    def _get_destinataires_pour(self, role):
        """Retourne la liste des destinataires possibles selon le rôle actuel."""
        env = request.env
        uid = env.user.id
        seen = set()
        result = []

        def add(user_id, name, role_label):
            if user_id and user_id != uid and user_id not in seen:
                seen.add(user_id)
                result.append({'user_id': user_id, 'name': name, 'role': role_label})

        # Administrateurs IIT — on prend les utilisateurs internes Odoo (share=False)
        # puis on enrichit le nom avec le profil iit.administrateur si dispo.
        internal_users = env['res.users'].sudo().search([
            ('share', '=', False),
            ('active', '=', True),
            ('id', '!=', uid),
        ])
        for u in internal_users:
            admin_rec = env['iit.administrateur'].sudo().search(
                [('user_id', '=', u.id)], limit=1
            )
            display_name = admin_rec.name if admin_rec else u.name
            add(u.id, display_name, 'Administrateur IIT')

        if role == 'etudiant':
            etudiant = env['iit.etudiant'].sudo().search(
                [('user_id', '=', uid)], limit=1
            )
            if etudiant:
                stage = env['iit.stage'].sudo().search(
                    [('etudiant_id', '=', etudiant.id)],
                    order='date_debut desc', limit=1
                )
                if stage:
                    enc_ac = stage.encadreur_academique_id
                    enc_en = stage.encadreur_entreprise_id
                    if enc_ac and enc_ac.user_id:
                        add(enc_ac.user_id.id, enc_ac.name, 'Encadreur académique')
                    if enc_en and enc_en.user_id:
                        add(enc_en.user_id.id, enc_en.name, 'Encadreur entreprise')

        elif role == 'enseignant':
            enseignant = env['iit.enseignant'].sudo().search(
                [('user_id', '=', uid)], limit=1
            )
            if enseignant:
                stages = env['iit.stage'].sudo().search(
                    [('encadreur_academique_id', '=', enseignant.id)]
                )
                for s in stages:
                    if s.etudiant_id.user_id:
                        add(s.etudiant_id.user_id.id, s.etudiant_id.name, 'Étudiant')

        elif role == 'encadreur':
            encadreur = env['iit.encadreur.entreprise'].sudo().search(
                [('user_id', '=', uid)], limit=1
            )
            if encadreur:
                stages = env['iit.stage'].sudo().search(
                    [('encadreur_entreprise_id', '=', encadreur.id)]
                )
                for s in stages:
                    if s.etudiant_id.user_id:
                        add(s.etudiant_id.user_id.id, s.etudiant_id.name, 'Étudiant')

        # entreprise → Admin seulement (déjà ajouté en haut)
        return result

    def _messagerie_liste(self, role, guard):
        """Route liste des conversations — logique commune."""
        if not guard:
            return request.redirect('/web/login')
        uid = request.env.user.id
        return request.render('iit_gestion_stages.portal_messagerie_liste', {
            'role':                 role,
            'conversations':        self._get_conversations_pour(uid),
            'destinataires':        self._get_destinataires_pour(role),
            'nb_messages_non_lus':  self._get_nb_messages_non_lus(uid),
            'nb_notifications':     self._get_nb_notifications(),
        })

    def _messagerie_nouveau(self, role, guard, **kw):
        """Route nouvelle conversation — logique commune."""
        if not guard:
            return request.redirect('/web/login')
        uid = request.env.user.id
        destinataires = self._get_destinataires_pour(role)
        error = None

        if request.httprequest.method == 'POST':
            sujet = kw.get('sujet', '').strip()
            contenu = kw.get('contenu', '').strip()
            try:
                dest_id = int(kw.get('destinataire_id', 0))
            except (ValueError, TypeError):
                dest_id = 0

            if not sujet or not contenu or not dest_id:
                error = 'Veuillez remplir tous les champs.'
            else:
                dest_user = request.env['res.users'].sudo().browse(dest_id)
                if dest_user.exists():
                    conv = request.env['iit.conversation'].sudo().create({
                        'sujet': sujet,
                        'initiateur_id': uid,
                        'participants_ids': [(6, 0, [uid, dest_id])],
                    })
                    request.env['iit.message.interne'].sudo().create({
                        'conversation_id': conv.id,
                        'contenu': contenu,
                        'expediteur_id': uid,
                        'lu_par_ids': [(4, uid)],
                    })
                    return request.redirect(
                        f'/iit/{role}/messages/{conv.id}'
                    )

        return request.render('iit_gestion_stages.portal_messagerie_nouveau', {
            'role':                role,
            'destinataires':       destinataires,
            'nb_messages_non_lus': self._get_nb_messages_non_lus(uid),
            'nb_notifications':    self._get_nb_notifications(),
            'error':               error,
        })

    def _messagerie_detail(self, conv_id, role, guard):
        """Route détail d'une conversation — logique commune."""
        if not guard:
            return request.redirect('/web/login')
        uid = request.env.user.id
        conv = request.env['iit.conversation'].sudo().browse(conv_id)
        if not conv.exists() or uid not in conv.participants_ids.ids:
            return request.redirect(f'/iit/{role}/messages')
        # Marquer les messages comme lus
        for msg in conv.message_ids:
            if uid not in msg.lu_par_ids.ids:
                msg.sudo().lu_par_ids = [(4, uid)]
        return request.render('iit_gestion_stages.portal_messagerie_detail', {
            'role':                role,
            'conversation':        conv,
            'conversations':       self._get_conversations_pour(uid),
            'destinataires':       self._get_destinataires_pour(role),
            'nb_messages_non_lus': self._get_nb_messages_non_lus(uid),
            'nb_notifications':    self._get_nb_notifications(),
        })

    def _messagerie_repondre(self, conv_id, role, guard, **kw):
        """Route réponse — logique commune."""
        if not guard:
            return request.redirect('/web/login')
        uid = request.env.user.id
        conv = request.env['iit.conversation'].sudo().browse(conv_id)
        if conv.exists() and uid in conv.participants_ids.ids:
            contenu = kw.get('contenu', '').strip()
            if contenu and conv.statut == 'ouvert':
                request.env['iit.message.interne'].sudo().create({
                    'conversation_id': conv_id,
                    'contenu': contenu,
                    'expediteur_id': uid,
                    'lu_par_ids': [(4, uid)],
                })
        return request.redirect(f'/iit/{role}/messages/{conv_id}')

    # ═══════════════════════════════════════════════════════════
    #  MESSAGERIE — ROUTES ÉTUDIANT
    # ═══════════════════════════════════════════════════════════

    @http.route('/iit/etudiant/messages', type='http', auth='user')
    def etudiant_messages(self, **kw):
        return self._messagerie_liste('etudiant', self._get_etudiant())

    @http.route('/iit/etudiant/messages/nouveau', type='http', auth='user',
                methods=['GET', 'POST'])
    def etudiant_messages_nouveau(self, **kw):
        return self._messagerie_nouveau('etudiant', self._get_etudiant(), **kw)

    @http.route('/iit/etudiant/messages/<int:conv_id>', type='http', auth='user')
    def etudiant_messages_detail(self, conv_id, **kw):
        return self._messagerie_detail(conv_id, 'etudiant', self._get_etudiant())

    @http.route('/iit/etudiant/messages/<int:conv_id>/repondre', type='http',
                auth='user', methods=['POST'])
    def etudiant_messages_repondre(self, conv_id, **kw):
        return self._messagerie_repondre(conv_id, 'etudiant', self._get_etudiant(), **kw)

    # ═══════════════════════════════════════════════════════════
    #  MESSAGERIE — ROUTES ENSEIGNANT
    # ═══════════════════════════════════════════════════════════

    @http.route('/iit/enseignant/messages', type='http', auth='user')
    def enseignant_messages(self, **kw):
        return self._messagerie_liste('enseignant', self._get_enseignant())

    @http.route('/iit/enseignant/messages/nouveau', type='http', auth='user',
                methods=['GET', 'POST'])
    def enseignant_messages_nouveau(self, **kw):
        return self._messagerie_nouveau('enseignant', self._get_enseignant(), **kw)

    @http.route('/iit/enseignant/messages/<int:conv_id>', type='http', auth='user')
    def enseignant_messages_detail(self, conv_id, **kw):
        return self._messagerie_detail(conv_id, 'enseignant', self._get_enseignant())

    @http.route('/iit/enseignant/messages/<int:conv_id>/repondre', type='http',
                auth='user', methods=['POST'])
    def enseignant_messages_repondre(self, conv_id, **kw):
        return self._messagerie_repondre(conv_id, 'enseignant', self._get_enseignant(), **kw)

    # ═══════════════════════════════════════════════════════════
    #  MESSAGERIE — ROUTES ENTREPRISE
    # ═══════════════════════════════════════════════════════════

    @http.route('/iit/entreprise/messages', type='http', auth='user')
    def entreprise_messages(self, **kw):
        return self._messagerie_liste('entreprise', self._get_entreprise())

    @http.route('/iit/entreprise/messages/nouveau', type='http', auth='user',
                methods=['GET', 'POST'])
    def entreprise_messages_nouveau(self, **kw):
        return self._messagerie_nouveau('entreprise', self._get_entreprise(), **kw)

    @http.route('/iit/entreprise/messages/<int:conv_id>', type='http', auth='user')
    def entreprise_messages_detail(self, conv_id, **kw):
        return self._messagerie_detail(conv_id, 'entreprise', self._get_entreprise())

    @http.route('/iit/entreprise/messages/<int:conv_id>/repondre', type='http',
                auth='user', methods=['POST'])
    def entreprise_messages_repondre(self, conv_id, **kw):
        return self._messagerie_repondre(conv_id, 'entreprise', self._get_entreprise(), **kw)

    # ═══════════════════════════════════════════════════════════
    #  MESSAGERIE — ROUTES ENCADREUR ENTREPRISE
    # ═══════════════════════════════════════════════════════════

    @http.route('/iit/encadreur/messages', type='http', auth='user')
    def encadreur_messages(self, **kw):
        return self._messagerie_liste('encadreur', self._get_encadreur_entreprise())

    @http.route('/iit/encadreur/messages/nouveau', type='http', auth='user',
                methods=['GET', 'POST'])
    def encadreur_messages_nouveau(self, **kw):
        return self._messagerie_nouveau('encadreur', self._get_encadreur_entreprise(), **kw)

    @http.route('/iit/encadreur/messages/<int:conv_id>', type='http', auth='user')
    def encadreur_messages_detail(self, conv_id, **kw):
        return self._messagerie_detail(conv_id, 'encadreur', self._get_encadreur_entreprise())

    @http.route('/iit/encadreur/messages/<int:conv_id>/repondre', type='http',
                auth='user', methods=['POST'])
    def encadreur_messages_repondre(self, conv_id, **kw):
        return self._messagerie_repondre(conv_id, 'encadreur', self._get_encadreur_entreprise(), **kw)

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
