import * as vscode from "vscode";
import { ApiClient } from "./api/client";
import { login } from "./commands/login";
import { runAgent } from "./commands/runAgent";
import { refresh } from "./commands/refresh";
import { approve } from "./commands/approve";
import { reject } from "./commands/reject";
import { AgentsTreeDataProvider } from "./views/agentsTree";
import { ExecutionsTreeDataProvider } from "./views/executionsTree";
import { ApprovalsTreeDataProvider } from "./views/approvalsTree";

export function activate(context: vscode.ExtensionContext) {
    const api = new ApiClient(context);

    // Register commands
    const loginCommand = vscode.commands.registerCommand(
        "agentPlatform.login",
        () => login(api)
    );

    const runAgentCommand = vscode.commands.registerCommand(
        "agentPlatform.runAgent",
        () => runAgent(api)
    );

    const refreshCommand = vscode.commands.registerCommand(
        "agentPlatform.refresh",
        () => refresh(api)
    );

    const approveCommand = vscode.commands.registerCommand(
        "agentPlatform.approve",
        () => handleApprove(api)
    );

    const rejectCommand = vscode.commands.registerCommand(
        "agentPlatform.reject",
        () => handleReject(api)
    );

    // Register tree views
    const agentsTreeProvider = new AgentsTreeDataProvider(api);
    const agentsTree = vscode.window.createTreeView(
        "agentPlatform.agents",
        { treeDataProvider: agentsTreeProvider }
    );
    context.subscriptions.push(agentsTree);

    const executionsTreeProvider = new ExecutionsTreeDataProvider(api);
    const executionsTree = vscode.window.createTreeView(
        "agentPlatform.executions",
        { treeDataProvider: executionsTreeProvider }
    );
    context.subscriptions.push(executionsTree);

    const approvalsTreeProvider = new ApprovalsTreeDataProvider(api);
    const approvalsTree = vscode.window.createTreeView(
        "agentPlatform.approvals",
        { treeDataProvider: approvalsTreeProvider }
    );
    context.subscriptions.push(approvalsTree);

    // Push all commands to context
    context.subscriptions.push(
        loginCommand,
        runAgentCommand,
        refreshCommand,
        approveCommand,
        rejectCommand
    );
}

async function handleApprove(api: ApiClient) {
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
        vscode.window.showInformationMessage(
            `Approval #${approvalId} accepted`
        );
    } catch (error) {
        vscode.window.showErrorMessage(
            `Failed to approve: ${error}`
        );
    }
}

async function handleReject(api: ApiClient) {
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
        vscode.window.showInformationMessage(
            `Approval #${approvalId} rejected`
        );
    } catch (error) {
        vscode.window.showErrorMessage(
            `Failed to reject: ${error}`
        );
    }
}

export function deactivate() {}