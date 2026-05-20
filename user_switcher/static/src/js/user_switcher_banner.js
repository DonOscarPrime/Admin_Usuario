/** @odoo-module **/

import { Component, useState, onMounted } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

/**
 * Banner en el systray que indica modo impersonación activo.
 * Permite volver a la sesión del administrador.
 */
export class UserSwitcherBanner extends Component {
    static template = "user_switcher.ImpersonationBanner";
    static props = {};

    setup() {
        this.userSwitcher = useService("userSwitcher");
        this.state = useState({
            isImpersonating: false,
            originalAdmin: null,
            currentUser: null,
            isLoading: false,
        });

        onMounted(async () => {
            try {
                const status = await this.userSwitcher.getStatus();
                this.state.isImpersonating = status.is_impersonating || false;
                if (status.is_impersonating) {
                    this.state.originalAdmin = status.original_admin || null;
                    this.state.currentUser = status.current_user || null;
                }
            } catch (e) {
                console.warn("UserSwitcherBanner: no se pudo obtener estado", e);
            }
        });
    }

    async restoreSession() {
        if (this.state.isLoading) return;
        this.state.isLoading = true;
        try {
            await this.userSwitcher.restoreAdminSession();
        } catch (e) {
            console.error("UserSwitcherBanner: error al restaurar sesión", e);
        } finally {
            this.state.isLoading = false;
        }
    }
}

registry.category("systray").add(
    "userSwitcherBanner",
    { Component: UserSwitcherBanner },
    { sequence: 1 }
);
