/** @odoo-module **/

import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { Component, onMounted, onWillUnmount, useState } from "@odoo/owl";

class AutoFlowDashboard extends Component {
    setup() {
        this.rpc = useService("rpc");
        this.state = useState({
            totalOrders: 0,
            inProgress: 0,
            awaitingApproval: 0,
            partsShortage: 0,
            completedToday: 0,
            delayedJobs: 0,
            onTrack: 0,
            needsAttention: 0,
            highRisk: 0,
        });
        this._refreshInterval = null;
        onMounted(() => {
            this._loadData();
            this._refreshInterval = setInterval(() => this._loadData(), 60000);
        });
        onWillUnmount(() => {
            if (this._refreshInterval) {
                clearInterval(this._refreshInterval);
            }
        });
    }

    async _loadData() {
        try {
            const today = new Date().toISOString().split("T")[0];

            const [allOrders, delayed, approvalPending, shortage, completedToday] =
                await Promise.all([
                    this.rpc("/web/dataset/call_kw", {
                        model: "af.service.order",
                        method: "search_count",
                        args: [[["stage_id.is_done", "=", false], ["stage_id.is_cancelled", "=", false]]],
                        kwargs: {},
                    }),
                    this.rpc("/web/dataset/call_kw", {
                        model: "af.service.order",
                        method: "search_count",
                        args: [[["delay_risk", "=", true]]],
                        kwargs: {},
                    }),
                    this.rpc("/web/dataset/call_kw", {
                        model: "af.service.order",
                        method: "search_count",
                        args: [[["approval_state", "=", "sent"]]],
                        kwargs: {},
                    }),
                    this.rpc("/web/dataset/call_kw", {
                        model: "af.service.order",
                        method: "search_count",
                        args: [[["parts_state", "=", "shortage"]]],
                        kwargs: {},
                    }),
                    this.rpc("/web/dataset/call_kw", {
                        model: "af.service.order",
                        method: "search_count",
                        args: [[["date_completed", "=", today]]],
                        kwargs: {},
                    }),
                ]);

            Object.assign(this.state, {
                totalOrders: allOrders,
                inProgress: allOrders,
                awaitingApproval: approvalPending,
                partsShortage: shortage,
                completedToday: completedToday,
                delayedJobs: delayed,
            });
        } catch (e) {
            console.warn("AutoFlow Dashboard: failed to load stats", e);
        }
    }
}

AutoFlowDashboard.template = "autoflow_360.Dashboard";

registry.category("actions").add("autoflow_360.dashboard", AutoFlowDashboard);
