"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.reject = reject;
const vscode = require("vscode");
async function reject(api, approvalId) {
    try {
        await api.post(`/approvals/${approvalId}/reject`, {});
        vscode.window.showInformationMessage(`Approval #${approvalId} rejected`);
    }
    catch (error) {
        vscode.window.showErrorMessage(`Failed to reject: ${error}`);
    }
}
//# sourceMappingURL=reject.js.map