import * as vscode from "vscode";
import { ApiClient } from "../api/client";

export async function refresh(api: ApiClient) {
    try {
        // Refresh all data by fetching from the API
        await api.get("/status");
        vscode.window.showInformationMessage(
            "Agent Platform refreshed"
        );
    } catch (error) {
        vscode.window.showErrorMessage(
            `Failed to refresh: ${error}`
        );
    }
}