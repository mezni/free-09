"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.activate = activate;
exports.deactivate = deactivate;
const vscode = require("vscode");
const client_1 = require("./api/client");
const login_1 = require("./commands/login");
const runAgent_1 = require("./commands/runAgent");
const refresh_1 = require("./commands/refresh");
const agentsTree_1 = require("./views/agentsTree");
const executionsTree_1 = require("./views/executionsTree");
const approvalsTree_1 = require("./views/approvalsTree");
function activate(context) {
    const api = new client_1.ApiClient(context);
    // Register commands
    const loginCommand = vscode.commands.registerCommand("agentPlatform.login", () => (0, login_1.login)(api));
    const runAgentCommand = vscode.commands.registerCommand("agentPlatform.runAgent", () => (0, runAgent_1.runAgent)(api));
    const refreshCommand = vscode.commands.registerCommand("agentPlatform.refresh", () => (0, refresh_1.refresh)(api));
    const approveCommand = vscode.commands.registerCommand("agentPlatform.approve", () => handleApprove(api));
    const rejectCommand = vscode.commands.registerCommand("agentPlatform.reject", () => handleReject(api));
    // Register tree views
    const agentsTreeProvider = new agentsTree_1.AgentsTreeDataProvider(api);
    const agentsTree = vscode.window.createTreeView("agentPlatform.agents", { treeDataProvider: agentsTreeProvider });
    context.subscriptions.push(agentsTree);
    const executionsTreeProvider = new executionsTree_1.ExecutionsTreeDataProvider(api);
    const executionsTree = vscode.window.createTreeView("agentPlatform.executions", { treeDataProvider: executionsTreeProvider });
    context.subscriptions.push(executionsTree);
    const approvalsTreeProvider = new approvalsTree_1.ApprovalsTreeDataProvider(api);
    const approvalsTree = vscode.window.createTreeView("agentPlatform.approvals", { treeDataProvider: approvalsTreeProvider });
    context.subscriptions.push(approvalsTree);
    // Push all commands to context
    context.subscriptions.push(loginCommand, runAgentCommand, refreshCommand, approveCommand, rejectCommand);
}
async function handleApprove(api) {
    const idInput = await vscode.window.showInputBox({
        prompt: "Enter Approval ID to approve",
        placeHolder: "e.g. 103",
    });
    if (!idInput) {
        return;
    }
    const approvalId = Number(idInput);
    if (isNaN(approvalId)) {
        vscode.window.showErrorMessage("Invalid approval ID");
        return;
    }
    try {
        await api.post(`/approvals/${approvalId}/approve`, {});
        vscode.window.showInformationMessage(`Approval #${approvalId} accepted`);
    }
    catch (error) {
        vscode.window.showErrorMessage(`Failed to approve: ${error}`);
    }
}
async function handleReject(api) {
    const idInput = await vscode.window.showInputBox({
        prompt: "Enter Approval ID to reject",
        placeHolder: "e.g. 103",
    });
    if (!idInput) {
        return;
    }
    const approvalId = Number(idInput);
    if (isNaN(approvalId)) {
        vscode.window.showErrorMessage("Invalid approval ID");
        return;
    }
    try {
        await api.post(`/approvals/${approvalId}/reject`, {});
        vscode.window.showInformationMessage(`Approval #${approvalId} rejected`);
    }
    catch (error) {
        vscode.window.showErrorMessage(`Failed to reject: ${error}`);
    }
}
function deactivate() { }
//# sourceMappingURL=extension.js.map