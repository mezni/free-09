"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.login = login;
const vscode = require("vscode");
async function login(api) {
    // Show a login prompt - in a real app this would involve an auth flow
    const token = await vscode.window.showInputBox({
        prompt: "Enter your authentication token",
        password: true,
    });
    if (!token) {
        return;
    }
    try {
        await api.setToken(token);
        vscode.window.showInformationMessage("Login successful! Token stored securely.");
    }
    catch (error) {
        vscode.window.showErrorMessage(`Failed to store token: ${error}`);
    }
}
//# sourceMappingURL=login.js.map