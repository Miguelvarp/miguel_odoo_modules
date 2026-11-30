/** @odoo-module **/

import { reactive } from "@odoo/owl";

/**
 * Shared Shop Floor selection: ids of the manufacturing orders whose card
 * tick box is ticked. Shared between the cards and the Merge button.
 * On work center tabs the cards are work orders; they select their MO.
 */
export const arpShopFloorSelection = reactive({
    ids: [],
    has(id) {
        return this.ids.includes(id);
    },
    toggle(id) {
        if (!id) {
            return;
        }
        const index = this.ids.indexOf(id);
        if (index >= 0) {
            this.ids.splice(index, 1);
        } else {
            this.ids.push(id);
        }
    },
    clear() {
        this.ids.splice(0, this.ids.length);
    },
});
