import * as vscode from "vscode";
import { ApiClient } from "../api/client";
export declare class ExecutionsTreeDataProvider implements vscode.TreeDataProvider<ExecutionTreeItem> {
    private _onDidChangeTreeData;
    readonly onDidChangeTreeData: vscode.Event<ExecutionTreeItem | undefined | null>;
    private api;
    constructor(api: ApiClient);
    refresh(): void;
    getChildren(parent?: ExecutionTreeItem): Promise<ExecutionTreeItem[]>;
    getTreeItem(element: ExecutionTreeItem): Promise<vscode.TreeItem>;
}
export interface ExecutionTreeData {
    id: number;
    status: string;
    agent_name: string;
}
export declare class ExecutionTreeItem extends vscode.TreeItem {
    readonly id: string;
    readonly label: string;
    readonly agentName?: string | undefined;
    constructor(id: string, label: string, agentName?: string | undefined);
}
//# sourceMappingURL=executionsTree.d.ts.map