"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.approve = approve;
const vscode = require("vscode");
async function approve(api, approvalId) {
    try {
        await api.post(`/approvals/${approvalId}/approve`, {});
        vscode.window.showInformationMessage(`Approval #${approvalId} accepted`);
    }
    catch (error) {
        vscode.window.showErrorMessage(`Failed to approve: ${error}`);
    }
}
//# sourceMappingURL=approve.js.map