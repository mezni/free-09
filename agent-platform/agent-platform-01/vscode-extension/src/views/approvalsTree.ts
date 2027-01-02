import * as vscode from "vscode";
import { ApiClient } from "../api/client";

export class ApprovalsTreeDataProvider implements vscode.TreeDataProvider<ApprovalTreeItem> {
    private _onDidChangeTreeData: vscode.EventEmitter<ApprovalTreeItem | undefined | null> = new vscode.EventEmitter<ApprovalTreeItem | undefined | null>();
    public readonly onDidChangeTreeData: vscode.Event<ApprovalTreeItem | undefined | null> = this._onDidChangeTreeData.event;

    private api: ApiClient;

    constructor(api: ApiClient) {
        this.api = api;
    }

    refresh(): void {
        this._onDidChangeTreeData.fire(undefined);
    }

    async getChildren(parent?: ApprovalTreeItem): Promise<ApprovalTreeItem[]> {
        if (parent) {
            return [];
        }

        try {
            const approvals = await this.api.get<Array<{ id: number; status: string; execution_id: number }>>("/approvals");
            return approvals.map(a => new ApprovalTreeItem(String(a.id), a.status, String(a.execution_id)));
        } catch (error) {
            vscode.window.showErrorMessage(
                `Failed to fetch approvals: ${error}`
            );
            return [];
        }
    }

    async getTreeItem(element: ApprovalTreeItem): Promise<vscode.TreeItem> {
        return element;
    }
}

export interface ApprovalTreeData {
    id: number;
    status: string;
    execution_id: number;
}

export class ApprovalTreeItem extends vscode.TreeItem {
    constructor(
        public readonly id: string,
        public readonly label: string,
        public readonly executionId?: string
    ) {
        super(label, vscode.TreeItemCollapsibleState.None);
        this.tooltip = `Approval #${id}`;
        this.contextValue = "approvalItem";
        if (executionId) {
            this.description = `Execution #${executionId}`;
        }
    }
}