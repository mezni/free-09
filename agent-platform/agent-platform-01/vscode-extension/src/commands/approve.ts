import * as vscode from "vscode";
import { ApiClient } from "../api/client";

export async function approve(api: ApiClient, approvalId: number) {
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