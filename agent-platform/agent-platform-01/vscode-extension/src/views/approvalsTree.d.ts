import * as vscode from "vscode";
import { ApiClient } from "../api/client";
export declare class ApprovalsTreeDataProvider implements vscode.TreeDataProvider<ApprovalTreeItem> {
    private _onDidChangeTreeData;
    readonly onDidChangeTreeData: vscode.Event<ApprovalTreeItem | undefined | null>;
    private api;
    constructor(api: ApiClient);
    refresh(): void;
    getChildren(parent?: ApprovalTreeItem): Promise<ApprovalTreeItem[]>;
    getTreeItem(element: ApprovalTreeItem): Promise<vscode.TreeItem>;
}
export interface ApprovalTreeData {
    id: number;
    status: string;
    execution_id: number;
}
export declare class ApprovalTreeItem extends vscode.TreeItem {
    readonly id: string;
    readonly label: string;
    readonly executionId?: string | undefined;
    constructor(id: string, label: string, executionId?: string | undefined);
}
//# sourceMappingURL=approvalsTree.d.ts.map