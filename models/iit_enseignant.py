# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class IitEnseignant(models.Model):
    _name = 'iit.enseignant'
    _description = 'Enseignant Encadreur IIT'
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
        string='Matricule enseignant',
        readonly=True,
        tracking=True,
        copy=False
    )
    telephone = fields.Char(
        string='Téléphone',
        tracking=True
    )
    specialite = fields.Char(
        string='Spécialité',
        required=True,
        tracking=True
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

    # ==================== PARAMÈTRES D'ENCADREMENT ====================
    nombre_max_etudiants = fields.Integer(
        string='Nombre max d\'étudiants',
        default=5,
        tracking=True
    )
    nombre_etudiants_encadres = fields.Integer(
        string='Etudiants encadrés actuellement',
        default=0,
        tracking=True
    )
    quota_disponible = fields.Boolean(
        string='Quota disponible',
        compute='_compute_quota'
    )

    # ==================== CONTRAINTES ====================
    _sql_constraints = [
        (
            'unique_matricule',
            'UNIQUE(matricule)',
            'Un enseignant avec ce matricule existe déjà !'
        )
    ]

    # ==================== MÉTHODES CALCULÉES ====================
    @api.depends('nom', 'prenom')
    def _compute_name(self):
        for rec in self:
            rec.name = f"{rec.nom or ''} {rec.prenom or ''}".strip()

    def _compute_type_compte(self):
        for rec in self:
            rec.type_compte = 'Enseignant'

    @api.depends('nombre_etudiants_encadres', 'nombre_max_etudiants')
    def _compute_quota(self):
        for rec in self:
            rec.quota_disponible = (
                rec.nombre_etudiants_encadres < rec.nombre_max_etudiants
            )

    # ==================== GÉNÉRATION MATRICULE ====================
    def _generate_matricule(self, nom, prenom):
        """Génère un matricule unique : ENS-[N][P1][P2]-[compteur]"""
        nom_letter = (nom or '').strip().upper()[:1]
        prenoms = (prenom or '').strip().split()
        p1 = prenoms[0][:1].upper() if prenoms else ''
        p2 = prenoms[1][:1].upper() if len(prenoms) > 1 else ''

        base = f"ENS-{nom_letter}{p1}{p2}-IIT"

        matricule = base
        counter = 0
        while self.search_count([('matricule', '=', matricule)]):
            counter += 1
            matricule = f"{base}-{counter:03d}"
        return matricule

    # ==================== CRÉATION UTILISATEUR PORTAIL ====================
    def _create_portal_user(self, email, password=None):
        """Crée un compte utilisateur portail lié à l'enseignant."""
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
        passwords = [vals.pop('password', None) for vals in vals_list]

        for vals in vals_list:
            if not vals.get('matricule'):
                vals['matricule'] = self._generate_matricule(
                    vals.get('nom', ''),
                    vals.get('prenom', ''),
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

    # ==================== MÉTHODES ====================
    @api.constrains('nombre_max_etudiants')
    def _check_nombre_max(self):
        for rec in self:
            if rec.nombre_max_etudiants <= 0:
                raise ValidationError(
                    'Le nombre maximum d\'étudiants doit être '
                    'supérieur à zéro !'
                )
