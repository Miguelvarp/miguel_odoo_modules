/** @odoo-module **/

import { useState } from "@odoo/owl";
import { patch } from "@web/core/utils/patch";
import { MrpDisplayRecord } from "@mrp_workorder/mrp_display/mrp_display_record";
import { arpShopFloorSelection } from "./selection";

patch(MrpDisplayRecord.prototype, {
    setup() {
        super.setup(...arguments);
        this.arpSelection = useState(arpShopFloorSelection);
    },

    /** Id of the MO behind this card (MO card or work order card). */
    get arpProductionId() {
        const record = this.props.record;
        if (record.resModel === "mrp.production") {
            return record.resId;
        }
        if (this.props.production?.resId) {
            return this.props.production.resId;
        }
        return record.data.production_id?.id || false;
    },

    get arpShowMergeCheckbox() {
        return !this.props.demoRecord && !!this.arpProductionId;
    },

    get arpIsSelected() {
        return this.arpSelection.has(this.arpProductionId);
    },

    arpToggleSelection() {
        this.arpSelection.toggle(this.arpProductionId);
    },
});
