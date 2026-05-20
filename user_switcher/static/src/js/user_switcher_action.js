/** @odoo-module **/

import { registry } from "@web/core/registry";

/**
 * Acción cliente para el botón "Acceder como este usuario".
 * Usa fetch nativo para evitar dependencias de imports que pueden
 * variar entre versiones de Odoo 17 Community.
 */
async function switchUserClientAction(env, action) {
    const userId = action.context && action.context.active_id;

    if (!userId) {
        console.error("UserSwitcher: No se encontró active_id en el contexto", action.context);
        if (env.services && env.services.notification) {
            env.services.notification.add("No se encontró el ID del usuario.", {
                type: "danger",
                title: "Error",
            });
        }
        return;
    }

    try {
        const response = await fetch("/web/user_switcher/switch", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                jsonrpc: "2.0",
                method: "call",
                id: 1,
                params: { target_user_id: userId },
            }),
        });

        const data = await response.json();

        if (data.error) {
            const msg = (data.error.data && data.error.data.message) || data.error.message || "Error del servidor";
            console.error("UserSwitcher server error:", data.error);
            if (env.services && env.services.notification) {
                env.services.notification.add(msg, { type: "danger", title: "Error" });
            } else {
                alert(msg);
            }
            return;
        }

        const result = data.result;

        if (result && result.success) {
            if (env.services && env.services.notification) {
                env.services.notification.add(
                    "Accediendo como: " + (result.target_user ? result.target_user.name : "usuario"),
                    { type: "warning", title: "🔑 Modo Impersonación Activo", sticky: false }
                );
            }
            setTimeout(function () {
                window.location.href = "/odoo";
            }, 800);
        } else {
            const errMsg = (result && result.error) || "Error desconocido";
            if (env.services && env.services.notification) {
                env.services.notification.add(errMsg, { type: "danger", title: "Error de Impersonación" });
            } else {
                alert(errMsg);
            }
        }
    } catch (error) {
        console.error("UserSwitcher fetch error:", error);
        if (env.services && env.services.notification) {
            env.services.notification.add("Error de red al cambiar de usuario.", { type: "danger" });
        } else {
            alert("Error de red al cambiar de usuario.");
        }
    }
}

registry.category("actions").add("user_switcher.switch_action", switchUserClientAction);
