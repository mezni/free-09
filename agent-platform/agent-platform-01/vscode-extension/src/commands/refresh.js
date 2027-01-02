"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.refresh = refresh;
const vscode = require("vscode");
async function refresh(api) {
    try {
        // Refresh all data by fetching from the API
        await api.get("/status");
        vscode.window.showInformationMessage("Agent Platform refreshed");
    }
    catch (error) {
        vscode.window.showErrorMessage(`Failed to refresh: ${error}`);
    }
}
//# sourceMappingURL=refresh.js.map