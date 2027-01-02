import * as vscode from "vscode";
import { ApiClient } from "../api/client";
export declare class AgentsTreeDataProvider implements vscode.TreeDataProvider<AgentTreeItem> {
    private _onDidChangeTreeData;
    readonly onDidChangeTreeData: vscode.Event<AgentTreeItem | undefined | null>;
    private api;
    constructor(api: ApiClient);
    refresh(): void;
    getChildren(parent?: AgentTreeItem): Promise<AgentTreeItem[]>;
    getTreeItem(element: AgentTreeItem): Promise<vscode.TreeItem>;
}
export interface AgentTreeData {
    id: number;
    name: string;
}
export declare class AgentTreeItem extends vscode.TreeItem {
    readonly id: string;
    readonly label: string;
    constructor(id: string, label: string);
}
//# sourceMappingURL=agentsTree.d.ts.map