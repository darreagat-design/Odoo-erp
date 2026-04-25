from odoo import _, api, fields, models
from odoo.exceptions import UserError


class RestaurantWaitlist(models.Model):
    _name = "restaurant.waitlist"
    _description = "Restaurant Waitlist"
    _order = "create_date desc, id desc"

    name = fields.Char(required=True, string="Customer Name")
    phone = fields.Char(string="Phone")
    party_size = fields.Integer(default=1, required=True, string="Party Size")
    state = fields.Selection(
        [
            ("waiting", "Waiting"),
            ("seated", "Seated"),
            ("cancelled", "Cancelled"),
        ],
        default="waiting",
        required=True,
        string="Status",
    )
    note = fields.Text(string="Notes")
    table_id = fields.Many2one(
        "restaurant.table",
        string="Mesa asignada",
        domain="[('floor_id.name', '=', 'Main Floor')]",
    )
    registration_date = fields.Datetime(
        string="Registration Date",
        related="create_date",
        store=False,
        readonly=True,
    )

    def action_mark_seated(self):
        self.ensure_one()
        for record in self:
            if not record.table_id:
                return {
                    "type": "ir.actions.act_window",
                    "name": _("Asignar mesa"),
                    "res_model": "restaurant.waitlist.assign.table.wizard",
                    "view_mode": "form",
                    "target": "new",
                    "context": {
                        "default_waitlist_id": record.id,
                    },
                }
        self.write({"state": "seated"})

    def action_cancel(self):
        self.write({"state": "cancelled"})

    def action_mark_waiting(self):
        self.write({"state": "waiting"})

    def action_assign_table_from_pos(self, table_id):
        self.ensure_one()
        table = self.env["restaurant.table"].browse(table_id).exists()
        if not table or table.floor_id.name != "Main Floor":
            raise UserError(_("Solo puedes asignar mesas del Main Floor."))
        self.write({
            "table_id": table.id,
            "state": "seated",
        })
        return True

    @api.model
    def action_create_from_pos(self, vals):
        name = (vals or {}).get("name", "").strip()
        if not name:
            raise UserError(_("Debes ingresar el nombre del cliente."))

        party_size = int((vals or {}).get("party_size") or 1)
        if party_size < 1:
            raise UserError(_("La cantidad de personas debe ser mayor o igual a 1."))

        record = self.create(
            {
                "name": name,
                "phone": (vals or {}).get("phone") or False,
                "party_size": party_size,
                "note": (vals or {}).get("note") or False,
                "state": "waiting",
            }
        )
        return record.id
