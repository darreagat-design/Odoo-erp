from odoo import fields, models


class RestaurantWaitlistAssignTableWizardLine(models.TransientModel):
    _name = "restaurant.waitlist.assign.table.wizard.line"
    _description = "Waitlist Table Selection Line"

    wizard_id = fields.Many2one(
        "restaurant.waitlist.assign.table.wizard",
        required=True,
        ondelete="cascade",
    )
    table_id = fields.Many2one(
        "restaurant.table",
        string="Mesa",
        required=True,
    )
    selected = fields.Boolean(string="Seleccionar")
    table_name = fields.Char(
        string="Mesa",
        compute="_compute_table_details",
        readonly=True,
    )
    seats = fields.Integer(
        string="Seats",
        compute="_compute_table_details",
        readonly=True,
    )
    shape = fields.Char(
        string="Shape",
        compute="_compute_table_details",
        readonly=True,
    )

    def _compute_table_details(self):
        shape_labels = dict(
            self.env["restaurant.table"]._fields["shape"].selection
        )
        for line in self:
            line.table_name = line.table_id.display_name or ""
            line.seats = line.table_id.seats or 0
            line.shape = shape_labels.get(line.table_id.shape, line.table_id.shape or "")
