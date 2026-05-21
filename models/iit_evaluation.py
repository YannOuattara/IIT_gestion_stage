# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class IitEvaluation(models.Model):
    _name = 'iit.evaluation'
    _description = 'Evaluation de stage'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'reference'

    # ==================== INFORMATIONS ====================
    reference = fields.Char(
        string='Référence',
        readonly=True,
        copy=False,
        default='Nouveau'
    )
    type_evaluation = fields.Selection([
        ('academique', 'Evaluation académique'),
        ('professionnelle', 'Evaluation professionnelle'),
    ],
        string='Type d\'évaluation',
        required=True,
        tracking=True
    )
    date_evaluation = fields.Date(
        string='Date d\'évaluation',
        default=fields.Date.today,
        tracking=True
    )
    note_travail = fields.Float(
        string='Note travail /20',
        tracking=True
    )
    note_comportement = fields.Float(
        string='Note comportement /20',
        tracking=True
    )
    note_competences = fields.Float(
        string='Note compétences /20',
        tracking=True
    )
    note_globale = fields.Float(
        string='Note globale /20',
        compute='_compute_note_globale',
        store=True
    )
    appreciation = fields.Selection([
        ('insuffisant', 'Insuffisant'),
        ('passable', 'Passable'),
        ('assez_bien', 'Assez bien'),
        ('bien', 'Bien'),
        ('tres_bien', 'Très bien'),
        ('excellent', 'Excellent'),
    ],
        string='Appréciation',
        compute='_compute_appreciation',
        store=True
    )
    commentaires = fields.Text(
        string='Commentaires'
    )

    # ==================== NOTES PORTAIL (encadreur entreprise) ====================
    note_outils = fields.Integer(string='Maîtrise des outils', default=0)
    note_qualite = fields.Integer(string='Qualité du travail', default=0)
    note_autonomie = fields.Integer(string='Autonomie', default=0)
    note_resolution = fields.Integer(string='Résolution de problèmes', default=0)
    note_ponctualite = fields.Integer(string='Ponctualité / Assiduité', default=0)
    note_delais = fields.Integer(string='Respect des délais', default=0)
    note_integration = fields.Integer(string='Intégration dans l\'équipe', default=0)
    note_communication = fields.Integer(string='Communication', default=0)
    note_calculee = fields.Float(
        string='Note calculée /20',
        compute='_compute_note_calculee',
        store=True
    )
    statut = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('soumise', 'Soumise'),
    ], string='Statut portail', default='brouillon', tracking=True)
    recommandation = fields.Selection([
        ('favorable', 'Favorable'),
        ('reserve', 'Réservé'),
        ('defavorable', 'Défavorable'),
    ], string='Recommandation', tracking=True)
    appreciation_texte = fields.Text(string='Appréciation générale')

    # ==================== RELATIONS ====================
    stage_id = fields.Many2one(
        'iit.stage',
        string='Stage',
        required=True,
        ondelete='cascade',
        tracking=True
    )
    evaluateur_enseignant_id = fields.Many2one(
        'iit.enseignant',
        string='Enseignant évaluateur',
        tracking=True
    )
    evaluateur_encadreur_id = fields.Many2one(
        'iit.encadreur.entreprise',
        string='Encadreur évaluateur',
        tracking=True
    )

    # ==================== MÉTHODES CALCULÉES ====================
    @api.depends('note_outils', 'note_qualite', 'note_autonomie', 'note_resolution',
                 'note_ponctualite', 'note_delais', 'note_integration', 'note_communication')
    def _compute_note_calculee(self):
        fields_portail = [
            'note_outils', 'note_qualite', 'note_autonomie', 'note_resolution',
            'note_ponctualite', 'note_delais', 'note_integration', 'note_communication',
        ]
        for rec in self:
            notes = [getattr(rec, f) for f in fields_portail if getattr(rec, f)]
            avg5 = sum(notes) / len(notes) if notes else 0
            rec.note_calculee = round(avg5 * 4, 1)

    @api.depends('note_travail', 'note_comportement', 'note_competences')
    def _compute_note_globale(self):
        for rec in self:
            notes = [
                n for n in [
                    rec.note_travail,
                    rec.note_comportement,
                    rec.note_competences
                ] if n
            ]
            rec.note_globale = sum(notes) / len(notes) if notes else 0

    @api.depends('note_globale')
    def _compute_appreciation(self):
        for rec in self:
            note = rec.note_globale
            if note < 8:
                rec.appreciation = 'insuffisant'
            elif note < 10:
                rec.appreciation = 'passable'
            elif note < 12:
                rec.appreciation = 'assez_bien'
            elif note < 14:
                rec.appreciation = 'bien'
            elif note < 16:
                rec.appreciation = 'tres_bien'
            else:
                rec.appreciation = 'excellent'

    # ==================== CONTRAINTES ====================
    @api.constrains('note_travail', 'note_comportement', 'note_competences')
    def _check_notes(self):
        for rec in self:
            for note in [
                rec.note_travail,
                rec.note_comportement,
                rec.note_competences
            ]:
                if note and (note < 0 or note > 20):
                    raise ValidationError(
                        'Les notes doivent être comprises entre 0 et 20 !'
                    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('reference', 'Nouveau') == 'Nouveau':
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'iit.evaluation'
                ) or 'Nouveau'
        return super().create(vals_list)