/** @odoo-module */

import { patch } from "@web/core/utils/patch";
import { PosOrderline } from "@point_of_sale/app/models/pos_order_line";
import { PosOrder } from "@point_of_sale/app/models/pos_order";

patch(PosOrderline.prototype, {
    setup(vals) {
        super.setup(...arguments);
        this.mna_lot_id = vals.mna_lot_id || false;
    },
    setMnaLot(lotId) {
        this.mna_lot_id = lotId;
    },
    getMnaLot() {
        return this.mna_lot_id;
    },
    getDisplayData() {
        return {
            ...super.getDisplayData(...arguments),
            mnaLotName: this.mna_lot_id ? this.mna_lot_id.name : "",
        };
    },
});

patch(PosOrder.prototype, {
    setup() {
        super.setup(...arguments);
    },
    // Validate lot assignment before payment; extend as needed for UI flow.
    async pay() {
        if (this.config.mna_scan_lot_required) {
            for (const line of this.get_orderlines()) {
                if (line.product_tracking === "lot" && !line.getMnaLot()) {
                    this.env.services.notification.add("A batch/lot is required for " + line.get_full_name(), {
                        type: "danger",
                    });
                    return;
                }
            }
        }
        return super.pay(...arguments);
    },
});
