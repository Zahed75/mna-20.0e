/** @odoo-module */

import { patch } from "@web/core/utils/patch";
import { PosOrderline } from "@point_of_sale/app/models/pos_order_line";
import { PosOrder } from "@point_of_sale/app/models/pos_order";
import { ProductScreen } from "@point_of_sale/app/screens/product_screen/product_screen";
import { Orderline } from "@point_of_sale/app/components/orderline/orderline";
import { PosStore } from "@point_of_sale/app/services/pos_store";
import { _t } from "@web/core/l10n/translation";
import { makeAwaitable } from "@point_of_sale/app/utils/make_awaitable_dialog";
import { SelectionPopup } from "@point_of_sale/app/components/popups/selection_popup/selection_popup";

patch(PosOrderline.prototype, {
    setup(vals) {
        super.setup(...arguments);
        this.mna_lot_id = vals.mna_lot_id || false;
        if (this.mna_lot_id) {
            this.setPackLotLines({
                modifiedPackLotLines: {},
                newPackLotLines: [{ lot_name: this.mna_lot_id.name }],
            });
        }
    },
    setMnaLot(lot) {
        this.mna_lot_id = lot || false;
        if (lot) {
            this.setPackLotLines({
                modifiedPackLotLines: {},
                newPackLotLines: [{ lot_name: lot.name }],
            });
        }
    },
    getMnaLot() {
        return this.mna_lot_id;
    },
    getDisplayData() {
        return {
            ...super.getDisplayData(...arguments),
            mnaLotName: this.mna_lot_id ? this.mna_lot_id.name : "",
            mnaLotBarcode: this.mna_lot_id ? this.mna_lot_id.mna_batch_barcode : "",
            mnaLotAvailable: this.mna_lot_id ? this.mna_lot_id.mna_qty_available : 0,
        };
    },
    canBeMergedWith(orderline) {
        // Do not merge lines that belong to different batches.
        if (this.mna_lot_id?.id !== orderline.mna_lot_id?.id) {
            return false;
        }
        return super.canBeMergedWith(...arguments);
    },
});

patch(Orderline.prototype, {
    get lineScreenValues() {
        const vals = super.lineScreenValues;
        if (!this.line.order_id) {
            return vals;
        }
        const lot = this.line.getMnaLot();
        vals.mnaLotName = lot ? lot.name : "";
        vals.mnaLotBarcode = lot ? lot.mna_batch_barcode : "";
        vals.mnaLotAvailable = lot ? lot.mna_qty_available : 0;
        return vals;
    },
});

patch(PosStore.prototype, {
    async handleOrderLineConfiguration(order, values, code, vals, options, configure) {
        // Bypass the standard lot/serial popup for MNA batch-managed products.
        // The cashier assigns a batch via barcode scan or the Select Batch button.
        if (values.product_tmpl_id.isTracked()) {
            return {};
        }
        return super.handleOrderLineConfiguration(...arguments);
    },
});

patch(ProductScreen.prototype, {
    async _barcodeProductAction(code) {
        const lot = this._mnaFindLotByBarcode(code.base_code);
        if (lot) {
            const product = lot.product_id;
            if (!product) {
                this.notification.add(_t("Batch found but product is not loaded."), { type: "danger" });
                return;
            }
            if (!(await this.pos.canAddProductToCurrentOrder(product.product_tmpl_id))) {
                return;
            }
            const line = await this.pos.addLineToCurrentOrder(
                { product_id: product, product_tmpl_id: product.product_tmpl_id, mna_lot_id: lot },
                { code },
                false
            );
            if (line) {
                line.setMnaLot(lot);
                this.showOptionalProductPopupIfNeeded(product);
            }
            this.numberBuffer.reset();
            return;
        }
        return super._barcodeProductAction(...arguments);
    },

    _mnaFindLotByBarcode(barcode) {
        if (!barcode) {
            return false;
        }
        const lots = this.pos.models["stock.lot"].getAll();
        return lots.find((lot) => lot.mna_batch_barcode === barcode);
    },

    async addProductToOrder(product) {
        const isTracked = product.isTracked?.();
        // Add tracked products without the standard lot popup so the cashier
        // can assign a batch afterwards through the Select Batch button.
        const configure = isTracked ? false : undefined;
        const line = await this.pos.addLineToCurrentOrder(
            { product_tmpl_id: product },
            {},
            configure
        );
        if (line) {
            if (isTracked) {
                this.currentOrder.selectOrderline(line);
                await this._mnaSelectLotForSelectedLine();
            } else {
                this.showOptionalProductPopupIfNeeded(product);
            }
        }
        return line;
    },

    async _mnaSelectLotForSelectedLine() {
        const line = this.currentOrder.getSelectedOrderline();
        if (!line) {
            this.notification.add(_t("Please select an order line first."), { type: "warning" });
            return;
        }
        const product = line.getProduct();
        if (!product) {
            return;
        }
        const lots = this.pos.models["stock.lot"].getAll().filter(
            (lot) => lot.product_id?.id === product.id && lot.mna_qty_available > 0
        );
        if (!lots.length) {
            this.notification.add(_t("No available batches for %s.", product.display_name), { type: "warning" });
            return;
        }
        const list = lots.map((lot) => ({
            id: lot.id,
            label: `${lot.name} (${lot.mna_batch_barcode}) - Avail: ${lot.mna_qty_available}`,
            isSelected: line.getMnaLot()?.id === lot.id,
            item: lot,
        }));
        const selected = await makeAwaitable(this.dialog, SelectionPopup, {
            title: _t("Select Batch for %s", product.display_name),
            list,
        });
        if (selected) {
            line.setMnaLot(selected);
        }
    },
});

patch(PosOrder.prototype, {
    pay() {
        const config = this.config;
        if (config.mna_scan_lot_required) {
            for (const line of this.get_orderlines()) {
                if (line.product_id?.tracking === "lot" && !line.getMnaLot()) {
                    this.env.services.notification.add(
                        _t("A batch is required for %s.", line.getFullProductName()),
                        { type: "danger" }
                    );
                    return;
                }
            }
        }
        return super.pay(...arguments);
    },
});
