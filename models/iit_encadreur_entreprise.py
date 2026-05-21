# -*- coding: utf-8 -*-

from odoo import models, fields, api


class IitEncadreurEntreprise(models.Model):
    _name = 'iit.encadreur.entreprise'
    _description = 'Encadreur Entreprise IIT'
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
    poste = fields.Char(
        string='Poste',
        required=True,
        tracking=True
    )
    numero_employe = fields.Char(
        string='Numéro employé',
        readonly=True,
        tracking=True,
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
    telephone = fields.Char(
        string='Téléphone'
    )

    # ==================== RELATIONS ====================
    entreprise_id = fields.Many2one(
        'iit.entreprise',
        string='Entreprise',
        required=True,
        ondelete='cascade',
        tracking=True
    )
    user_id = fields.Many2one(
        'res.users',
        string='Compte utilisateur',
        ondelete='set null',
        copy=False,
        readonly=True
    )
    actif = fields.Boolean(
        string='Actif',
        default=True,
        tracking=True
    )

    # ==================== GÉNÉRATION NUMÉRO EMPLOYÉ ====================
    def _generate_numero_employe(self, nom, prenom, entreprise):
        """Génère un numéro employé : EMP-[entreprise]-[N][P1][P2]-[compteur]"""
        nom_letter = (nom or '').strip().upper()[:1]
        prenoms = (prenom or '').strip().split()
        p1 = prenoms[0][:1].upper() if prenoms else ''
        p2 = prenoms[1][:1].upper() if len(prenoms) > 1 else ''
        entreprise_name = (entreprise.nom or '').strip() if entreprise else ''

        base = f"EMP-{entreprise_name}-{nom_letter}{p1}{p2}"

        numero = base
        counter = 0
        while self.search_count([('numero_employe', '=', numero)]):
            counter += 1
            numero = f"{base}-{counter:03d}"
        return numero

    initiales = fields.Char(
        string='Initiales',
        compute='_compute_initiales',
        store=False
    )

    # ==================== MÉTHODES CALCULÉES ====================
    @api.depends('nom', 'prenom')
    def _compute_name(self):
        for rec in self:
            rec.name = f"{rec.nom or ''} {rec.prenom or ''}".strip()

    @api.depends('nom', 'prenom')
    def _compute_initiales(self):
        for rec in self:
            n = (rec.nom or '')[:1].upper()
            p = (rec.prenom or '')[:1].upper()
            rec.initiales = f"{n}{p}" if (n or p) else 'EE'

    # ==================== CRÉATION UTILISATEUR PORTAIL ====================
    def _create_portal_user(self, email, password=None):
        """Crée un compte utilisateur portail lié à l'encadreur entreprise."""
        self.ensure_one()
        portal_group = self.env.ref('base.group_portal')
        user = self.env['res.users'].sudo().create({
            'name': f"{self.name}:Encadreur entreprise",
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
            if not vals.get('numero_employe'):
                entreprise = self.env['iit.entreprise'].browse(
                    vals.get('entreprise_id')
                ) if vals.get('entreprise_id') else self.env['iit.entreprise']
                vals['numero_employe'] = self._generate_numero_employe(
                    vals.get('nom', ''),
                    vals.get('prenom', ''),
                    entreprise,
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

        if 'nom' in vals or 'prenom' in vals:
            for rec in self:
                if rec.user_id and rec.name:
                    rec.user_id.sudo().write({'name': f"{rec.name}:Encadreur entreprise"})

        return result