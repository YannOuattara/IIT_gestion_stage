# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class IitEtudiant(models.Model):
    _name = 'iit.etudiant'
    _description = 'Etudiant IIT'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'
    _order = 'name asc'

    # ==================== INFORMATIONS PERSONNELLES ====================
    name = fields.Char(
        string='Nom complet',
        compute='_compute_name',
        store=True
    )
    nom = fields.Char(
        string='Nom',
        required=True,
        tracking=True
    )
    prenom = fields.Char(
        string='Prénom',
        required=True,
        tracking=True
    )
    matricule = fields.Char(
        string='Matricule',
        readonly=True,
        tracking=True,
        copy=False
    )
    telephone = fields.Char(
        string='Téléphone',
        tracking=True
    )

    # ==================== INFORMATIONS ACADÉMIQUES ====================
    niveau = fields.Selection([
        ('l1', 'Licence 1 (L1)'),
        ('l2', 'Licence 2 (L2)'),
        ('l3', 'Licence 3 (L3)'),
        ('m1', 'Master 1 (M1)'),
        ('m2', 'Master 2 (M2)'),
    ],
        string='Niveau',
        required=True,
        tracking=True
    )
    filiere_id = fields.Many2one(
        'iit.filiere',
        string='Filière',
        required=True,
        tracking=True
    )
    annee_academique_id = fields.Many2one(
        'iit.annee.academique',
        string='Année académique',
        tracking=True
    )
    stage_actif_id = fields.Many2one(
        'iit.stage',
        string='Stage actif',
        compute='_compute_stage_actif',
        store=False,
    )

    # ==================== COMPTE UTILISATEUR ====================
    user_id = fields.Many2one(
        'res.users',
        string='Compte utilisateur',
        ondelete='cascade',
        copy=False
    )
    email = fields.Char(
        string='Email',
        tracking=True
    )
    password = fields.Char(
        string='Mot de passe',
        help='Laisser vide pour conserver le mot de passe actuel',
        copy=False
    )
    type_compte = fields.Char(
        string='Type de compte',
        compute='_compute_type_compte',
    )
    actif = fields.Boolean(
        string='Actif',
        default=True,
        tracking=True
    )

    # ==================== CONTRAINTES ====================
    _sql_constraints = [
        (
            'unique_matricule',
            'UNIQUE(matricule)',
            'Un étudiant avec ce matricule existe déjà !'
        )
    ]

    # ==================== MÉTHODES CALCULÉES ====================
    def _compute_stage_actif(self):
        Stage = self.env['iit.stage']
        for rec in self:
            stage = Stage.search(
                [('etudiant_id', '=', rec.id)],
                order='date_debut desc', limit=1
            )
            rec.stage_actif_id = stage.id if stage else False

    @api.depends('nom', 'prenom')
    def _compute_name(self):
        for rec in self:
            rec.name = f"{rec.nom or ''} {rec.prenom or ''}".strip()

    def _compute_type_compte(self):
        for rec in self:
            rec.type_compte = 'Étudiant'

    # ==================== GÉNÉRATION MATRICULE ====================
    def _generate_matricule(self, nom, prenom, annee_academique_id=None):
        """Génère un matricule unique : IIT-[N][P1][P2]-[AnnéeAcadémique]"""
        nom_letter = (nom or '').strip().upper()[:1]
        prenoms = (prenom or '').strip().split()
        p1 = prenoms[0][:1].upper() if prenoms else ''
        p2 = prenoms[1][:1].upper() if len(prenoms) > 1 else ''

        annee = ''
        if annee_academique_id:
            annee_rec = self.env['iit.annee.academique'].browse(annee_academique_id)
            annee = annee_rec.libelle or ''
        if not annee:
            annee_active = self.env['iit.annee.academique'].search(
                [('est_active', '=', True)], limit=1
            )
            annee = annee_active.libelle if annee_active else ''

        base = f"IIT-{nom_letter}{p1}{p2}-{annee}" if annee else f"IIT-{nom_letter}{p1}{p2}"

        # Garantir l'unicité en ajoutant un compteur si nécessaire
        matricule = base
        counter = 0
        while self.search_count([('matricule', '=', matricule)]):
            counter += 1
            matricule = f"{base}-{counter:03d}"
        return matricule

    # ==================== CRÉATION UTILISATEUR PORTAIL ====================
    def _create_portal_user(self, email, password=None):
        """Crée un compte utilisateur portail lié à l'étudiant."""
        self.ensure_one()
        portal_group = self.env.ref('base.group_portal')
        user = self.env['res.users'].sudo().create({
            'name': self.name,
            'login': email,
            'email': email,
            'groups_id': [(6, 0, [portal_group.id])],
        })
        if password:
            user.sudo().password = password
        return user

    # ==================== OVERRIDE CREATE ====================
    @api.model_create_multi
    def create(self, vals_list):
        # Extraire les mots de passe avant super() pour les traiter manuellement
        passwords = [vals.pop('password', None) for vals in vals_list]

        for vals in vals_list:
            if not vals.get('matricule'):
                vals['matricule'] = self._generate_matricule(
                    vals.get('nom', ''),
                    vals.get('prenom', ''),
                    vals.get('annee_academique_id'),
                )

        records = super().create(vals_list)

        for rec, pwd in zip(records, passwords):
            if rec.email and not rec.user_id:
                user = rec._create_portal_user(rec.email, pwd)
                rec.sudo().user_id = user.id

        return records

    # ==================== OVERRIDE WRITE ====================
    def write(self, vals):
        password = vals.pop('password', None)
        result = super().write(vals)

        if password:
            for rec in self:
                if rec.user_id:
                    rec.user_id.sudo().password = password

        if 'email' in vals and vals['email']:
            for rec in self:
                if rec.user_id:
                    rec.user_id.sudo().write({
                        'login': vals['email'],
                        'email': vals['email'],
                    })
                else:
                    user = rec._create_portal_user(vals['email'], password)
                    rec.sudo().user_id = user.id

        # Synchroniser le nom du compte utilisateur si nom/prénom changent
        if 'nom' in vals or 'prenom' in vals:
            for rec in self:
                if rec.user_id and rec.name:
                    rec.user_id.sudo().write({'name': rec.name})

        return result
        