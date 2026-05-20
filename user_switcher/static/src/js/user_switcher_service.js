/** @odoo-module **/

import { registry } from "@web/core/registry";
import { _t } from "@web/core/l10n/translation";

/**
 * Función interna para llamadas JSON-RPC usando fetch nativo.
 * Evita importar rpc de @web/core/network/rpc que puede variar entre builds.
 */
async function _jsonRpc(route, params) {
    const response = await fetch(route, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            jsonrpc: "2.0",
            method: "call",
            id: 1,
            params: params || {},
        }),
    });
    const data = await response.json();
    if (data.error) {
        const msg = (data.error.data && data.error.data.message) || data.error.message || "Server error";
        throw new Error(msg);
    }
    return data.result;
}

/**
 * Servicio de impersonación de usuarios.
 */
export const userSwitcherService = {
    dependencies: ["notification"],

    start(env, { notification }) {

        async function switchToUser(targetUserId, targetUserName) {
            try {
                const result = await _jsonRpc("/web/user_switcher/switch", {
                    target_user_id: targetUserId,
                });
                if (result.error) {
                    notification.add(result.error, {
                        type: "danger",
                        title: _t("Error de Impersonación"),
                    });
                    return false;
                }
                if (result.success) {
                    notification.add(
                        _t("Accediendo como: %s", targetUserName || (result.target_user && result.target_user.name) || "usuario"),
                        { type: "warning", title: _t("🔑 Modo Impersonación Activo"), sticky: false }
                    );
                    setTimeout(function () { window.location.href = "/odoo"; }, 1000);
                    return true;
                }
            } catch (error) {
                notification.add(_t("Error al cambiar de usuario. Verifica tus permisos."), {
                    type: "danger",
                    title: _t("Error"),
                });
                console.error("UserSwitcher switchToUser error:", error);
            }
            return false;
        }

        async function restoreAdminSession() {
            try {
                const result = await _jsonRpc("/web/user_switcher/restore", {});
                if (result.error) {
                    notification.add(result.error, {
                        type: "danger",
                        title: _t("Error al Restaurar Sesión"),
                    });
                    return false;
                }
                if (result.success) {
                    notification.add(
                        _t("Sesión restaurada. Bienvenido de vuelta, %s", result.admin && result.admin.name || "admin"),
                        { type: "success", title: _t("✅ Sesión Restaurada") }
                    );
                    setTimeout(function () { window.location.href = "/odoo"; }, 800);
                    return true;
                }
            } catch (error) {
                notification.add(_t("Error al restaurar la sesión de administrador."), {
                    type: "danger",
                    title: _t("Error"),
                });
                console.error("UserSwitcher restoreAdminSession error:", error);
            }
            return false;
        }

        async function getStatus() {
            try {
                const result = await _jsonRpc("/web/user_switcher/status", {});
                return result;
            } catch (error) {
                console.error("UserSwitcher getStatus error:", error);
                return { is_impersonating: false };
            }
        }

        return { switchToUser, restoreAdminSession, getStatus };
    },
};

registry.category("services").add("userSwitcher", userSwitcherService);
