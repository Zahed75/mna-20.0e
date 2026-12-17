/** @odoo-module */

import { patch } from "@web/core/utils/patch";
import { PaymentScreen } from "@point_of_sale/app/screens/payment_screen/payment_screen";
import { _t } from "@web/core/l10n/translation";

patch(PaymentScreen.prototype, {
    async validateOrder(isForceValidate) {
        const order = this.currentOrder;
        const config = this.pos.config;
        const creditPayment = order.paymentlines.find((p) =>
            p.payment_method.name.toLowerCase().includes("credit")
        );

        if (creditPayment && config.mna_credit_mode !== "disabled") {
            const partner = order.get_partner();
            if (!partner || !partner.mna_is_pos_eligible) {
                this.notification.add(_t("Credit sales require an approved POS customer."), {
                    type: "danger",
                });
                return;
            }
            const amount = order.get_total_with_tax();
            const projected = partner.mna_credit_exposure + amount;
            if (projected > partner.mna_credit_limit + 0.01) {
                if (config.mna_credit_mode === "manager_approval") {
                    this.notification.add(
                        _t("Credit limit exceeded. A manager override is required. Limit: %s, Projected: %s", partner.mna_credit_limit, projected),
                        { type: "danger" }
                    );
                } else {
                    this.notification.add(
                        _t("Credit limit exceeded. Limit: %s, Projected: %s", partner.mna_credit_limit, projected),
                        { type: "danger" }
                    );
                }
                return;
            }
        }
        return super.validateOrder(...arguments);
    },
});
