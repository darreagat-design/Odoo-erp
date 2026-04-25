/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { useService } from "@web/core/utils/hooks";
import { onMounted, onWillUnmount, useEffect, useState } from "@odoo/owl";
import { FloorScreen } from "@pos_restaurant/app/screens/floor_screen/floor_screen";

patch(FloorScreen.prototype, {
    setup() {
        super.setup(...arguments);
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.waitlistState = useState({
            loading: false,
            entries: [],
            lastLoadedAt: null,
            submitting: false,
            form: {
                name: "",
                phone: "",
                party_size: 1,
                note: "",
            },
        });
        this._waitlistRefreshInterval = null;

        onMounted(() => {
            this.loadWaitlistEntries();
            this._waitlistRefreshInterval = setInterval(() => this.loadWaitlistEntries(), 15000);
        });

        useEffect(
            () => {
                this.loadWaitlistEntries();
            },
            () => [this.state.selectedFloorId]
        );

        onWillUnmount(() => {
            if (this._waitlistRefreshInterval) {
                clearInterval(this._waitlistRefreshInterval);
            }
        });
    },

    get waitlistPanelEnabled() {
        return this.activeFloor?.name === "Main Floor";
    },

    get waitlistPanelTables() {
        return [...(this.activeTables || [])].sort((a, b) => a.table_number - b.table_number);
    },

    async loadWaitlistEntries() {
        if (!this.orm) {
            return;
        }
        this.waitlistState.loading = true;
        try {
            const entries = await this.orm.searchRead(
                "restaurant.waitlist",
                [["state", "=", "waiting"]],
                ["name", "phone", "party_size", "note", "create_date", "table_id"],
                {
                    order: "create_date desc",
                }
            );
            this.waitlistState.entries = entries;
            this.waitlistState.lastLoadedAt = new Date().toLocaleTimeString();
        } finally {
            this.waitlistState.loading = false;
        }
    },

    async assignWaitlistTable(entryId, tableId) {
        await this.orm.call("restaurant.waitlist", "action_assign_table_from_pos", [[entryId], tableId]);
        this.notification.add("Cliente asignado y marcado como atendido.", { type: "success" });
        await this.loadWaitlistEntries();
    },

    async createWaitlistEntry() {
        const form = this.waitlistState.form;
        if (!form.name.trim()) {
            this.notification.add("Ingresa el nombre del cliente.", { type: "warning" });
            return;
        }

        this.waitlistState.submitting = true;
        try {
            await this.orm.call("restaurant.waitlist", "action_create_from_pos", [
                {
                    name: form.name,
                    phone: form.phone,
                    party_size: Number(form.party_size || 1),
                    note: form.note,
                },
            ]);
            this.waitlistState.form.name = "";
            this.waitlistState.form.phone = "";
            this.waitlistState.form.party_size = 1;
            this.waitlistState.form.note = "";
            this.notification.add("Cliente agregado a la lista de espera.", { type: "success" });
            await this.loadWaitlistEntries();
        } finally {
            this.waitlistState.submitting = false;
        }
    },
});
