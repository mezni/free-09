import * as vscode from "vscode";
import { ApiClient } from "../api/client";

export class AgentsTreeDataProvider implements vscode.TreeDataProvider<AgentTreeItem> {
    private _onDidChangeTreeData: vscode.EventEmitter<AgentTreeItem | undefined | null> = new vscode.EventEmitter<AgentTreeItem | undefined | null>();
    public readonly onDidChangeTreeData: vscode.Event<AgentTreeItem | undefined | null> = this._onDidChangeTreeData.event;

    private api: ApiClient;

    constructor(api: ApiClient) {
        this.api = api;
    }

    refresh(): void {
        this._onDidChangeTreeData.fire(undefined);
    }

    async getChildren(parent?: AgentTreeItem): Promise<AgentTreeItem[]> {
        if (parent) {
            return [];
        }

        try {
            const agents = await this.api.get<Array<{ id: number; name: string }>>("/agents");
            return agents.map(a => new AgentTreeItem(String(a.id), a.name));
        } catch (error) {
            vscode.window.showErrorMessage(
                `Failed to fetch agents: ${error}`
            );
            return [];
        }
    }

    async getTreeItem(element: AgentTreeItem): Promise<vscode.TreeItem> {
        return element;
    }
}

export interface AgentTreeData {
    id: number;
    name: string;
}

export class AgentTreeItem extends vscode.TreeItem {
    constructor(
        public readonly id: string,
        public readonly label: string
    ) {
        super(label, vscode.TreeItemCollapsibleState.None);
        this.tooltip = `Agent ID: ${id}`;
        this.contextValue = "agentItem";
    }
}