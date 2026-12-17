/** @odoo-module **/

import { patch } from "@web/core/patch";
import { KnowledgeSidebarRow } from "@knowledge/components/sidebar/sidebar_row";

// The Knowledge sidebar can render rows whose article is transiently absent
// from the client store (e.g. after trashing/moving articles). Opening the
// row dropdown then crashed in onDropdownOpen with
// "Cannot read properties of undefined (reading 'last_edition_date')".
// Skip the handler when the article data is not (yet) available.
patch(KnowledgeSidebarRow.prototype, {
    async onDropdownOpen() {
        if (!this.props || !this.props.article) {
            return;
        }
        await super.onDropdownOpen(...arguments);
    },
});
