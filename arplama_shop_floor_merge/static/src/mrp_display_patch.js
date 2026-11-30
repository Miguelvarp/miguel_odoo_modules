/** @odoo-module **/

import { useState } from "@odoo/owl";
import { _t } from "@web/core/l10n/translation";
import { patch } from "@web/core/utils/patch";
import { ConfirmationDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { MrpDisplay } from "@mrp_workorder/mrp_display/mrp_display";
import { arpShopFloorSelection } from "./selection";

patch(MrpDisplay.prototype, {
    setup() {
        super.setup(...arguments);
        this.arpSelection = useState(arpShopFloorSelection);
        this.arpState = useState({ merging: false });
    },

    get arpSelectedCount() {
        return this.arpSelection.ids.length;
    },

    arpClearSelection() {
        this.arpSelection.clear();
    },

    arpOnClickMerge() {
        const count = this.arpSelectedCount;
        if (count < 2 || this.arpState.merging) {
            return;
        }
        this.dialogService.add(ConfirmationDialog, {
            title: _t("Merge manufacturing orders"),
            body: _t(
                "Merge the %s selected manufacturing orders into one? This cannot be undone.",
                count
            ),
            confirmLabel: _t("Merge"),
            confirm: () => this.arpMerge(),
            cancel: () => {},
        });
    },

    async arpMerge() {
        this.arpState.merging = true;
        try {
            const result = await this.orm.call("mrp.production", "arp_shop_floor_merge", [
                [...this.arpSelection.ids],
            ]);
            this.arpSelection.clear();
            this.notification.add(
                result?.merged_name
                    ? _t("Merged into %s", result.merged_name)
                    : _t("Manufacturing orders merged"),
                { type: "success" }
            );
            this.onClickRefresh();
        } finally {
            this.arpState.merging = false;
        }
    },
});
