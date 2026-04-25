from odoo import _, api, fields, models
from odoo.exceptions import UserError


class RestaurantWaitlistAssignTableWizard(models.TransientModel):
    _name = "restaurant.waitlist.assign.table.wizard"
    _description = "Assign Table to Waitlist Entry"

    waitlist_id = fields.Many2one(
        "restaurant.waitlist",
        string="Waitlist Entry",
        required=True,
    )
    table_id = fields.Many2one(
        "restaurant.table",
        string="Mesa disponible",
        domain="[('floor_id.name', '=', 'Main Floor')]",
    )
    line_ids = fields.One2many(
        "restaurant.waitlist.assign.table.wizard.line",
        "wizard_id",
        string="Mesas disponibles",
    )

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._populate_table_lines()
        return records

    def _populate_table_lines(self):
        Table = self.env["restaurant.table"]
        for wizard in self:
            if wizard.line_ids:
                continue
            tables = Table.search([("floor_id.name", "=", "Main Floor")], order="name")
            wizard.line_ids = [
                (
                    0,
                    0,
                    {
                        "table_id": table.id,
                    },
                )
                for table in tables
            ]

    def _get_selected_table(self):
        self.ensure_one()
        selected_lines = self.line_ids.filtered("selected")
        if len(selected_lines) > 1:
            raise UserError(_("Selecciona solo una mesa para continuar."))
        if selected_lines:
            return selected_lines.table_id
        return self.table_id

    def action_assign_and_seat(self):
        self.ensure_one()
        if not self.waitlist_id:
            raise UserError(_("No se encontro el registro de lista de espera."))
        table = self._get_selected_table()
        if not table:
            raise UserError(_("Selecciona una mesa del Main Floor para continuar."))
        self.waitlist_id.write({"table_id": table.id, "state": "seated"})
        return {"type": "ir.actions.act_window_close"}
