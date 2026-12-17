/** @odoo-module */

import { patch } from "@web/core/utils/patch";
import { PaymentScreen } from "@point_of_sale/app/screens/payment_screen/payment_screen";

patch(PaymentScreen.prototype, {
    async validateOrder(isForceValidate) {
        const order = this.currentOrder;
        const creditPayment = order.paymentlines.find(
            (p) => p.payment_method.name.toLowerCase().includes("credit")
        );
        if (creditPayment && this.pos.config.mna_credit_mode !== "disabled") {
            const partner = order.get_partner();
            if (!partner || !partner.mna_is_pos_eligible) {
                this.env.services.notification.add("Credit sales require an approved POS customer.", {
                    type: "danger",
                });
                return;
            }
        }
        return super.validateOrder(...arguments);
    },
});
