import * as vscode from "vscode";
import { ApiClient } from "../api/client";

export async function reject(api: ApiClient, approvalId: number) {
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