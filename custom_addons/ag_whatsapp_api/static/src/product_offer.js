import { Composer } from "@mail/core/common/composer";
import "@whatsapp/core/common/composer_patch";

import { _t } from "@web/core/l10n/translation";
import { registry } from "@web/core/registry";
import { isEventHandled } from "@web/core/utils/misc";
import { patch } from "@web/core/utils/patch";

const COMMAND = "product-offer";
const commandRegistry = registry.category("discuss.channel_commands");

commandRegistry.add(COMMAND, {
    condition: ({ channel, store }) =>
        channel?.channel_type === "whatsapp" && store.self_user && !store.self_user.share,
    help: _t("Send a product, for example /product-offer vexapos"),
    methodName: "execute_command_product_offer",
});

// WhatsApp locks the chat box once the 24-hour window closes. The box stays usable for
// this command only, which sends the approved template. Free text remains blocked.
patch(Composer.prototype, {
    get isProductOfferOnly() {
        const channel = this.thread?.channel;
        return (
            channel?.channel_type === "whatsapp" &&
            !this.state.active &&
            this.props.composer.whatsappThreadDisabled &&
            !channel.whatsapp_channel_blocked
        );
    },
    get isProductOfferTyped() {
        return this.props.composer.composerText.trim().split(/\s/)[0] === `/${COMMAND}`;
    },
    get placeholder() {
        if (this.isProductOfferOnly) {
            return _t("Conversation closed. Type /product-offer to send a product.");
        }
        return super.placeholder;
    },
    get isSendButtonDisabled() {
        if (this.isProductOfferOnly) {
            return !this.isProductOfferTyped;
        }
        return super.isSendButtonDisabled;
    },
    onKeydown(ev) {
        if (
            this.isProductOfferOnly &&
            ev.key === "Enter" &&
            !ev.shiftKey &&
            !ev.isComposing &&
            !isEventHandled(ev, "NavigableList.select") &&
            !document.querySelector(".o-we-SuggestionList .o-navigable")
        ) {
            ev.preventDefault();
            this.sendMessage();
            return;
        }
        return super.onKeydown(ev);
    },
    async sendMessage() {
        if (!this.isProductOfferOnly) {
            return super.sendMessage();
        }
        if (!this.isProductOfferTyped) {
            this.notification.add(
                _t("The 24-hour window is closed, so only /product-offer can be sent here."),
                { type: "warning" }
            );
            return;
        }
        const text = this.props.composer.composerText.trim();
        this.clear();
        await this.thread.channel.executeCommand(commandRegistry.get(COMMAND), text);
    },
});
