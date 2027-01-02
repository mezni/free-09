import * as vscode from "vscode";
import { ApiClient } from "../api/client";

export class ExecutionsTreeDataProvider implements vscode.TreeDataProvider<ExecutionTreeItem> {
    private _onDidChangeTreeData: vscode.EventEmitter<ExecutionTreeItem | undefined | null> = new vscode.EventEmitter<ExecutionTreeItem | undefined | null>();
    public readonly onDidChangeTreeData: vscode.Event<ExecutionTreeItem | undefined | null> = this._onDidChangeTreeData.event;

    private api: ApiClient;

    constructor(api: ApiClient) {
        this.api = api;
    }

    refresh(): void {
        this._onDidChangeTreeData.fire(undefined);
    }

    async getChildren(parent?: ExecutionTreeItem): Promise<ExecutionTreeItem[]> {
        if (parent) {
            return [];
        }

        try {
            const executions = await this.api.get<Array<{ id: number; status: string; agent_name: string }>>("/executions");
            return executions.map(e => new ExecutionTreeItem(String(e.id), e.status, e.agent_name));
        } catch (error) {
            vscode.window.showErrorMessage(
                `Failed to fetch executions: ${error}`
            );
            return [];
        }
    }

    async getTreeItem(element: ExecutionTreeItem): Promise<vscode.TreeItem> {
        return element;
    }
}

export interface ExecutionTreeData {
    id: number;
    status: string;
    agent_name: string;
}

export class ExecutionTreeItem extends vscode.TreeItem {
    constructor(
        public readonly id: string,
        public readonly label: string,
        public readonly agentName?: string
    ) {
        super(label, vscode.TreeItemCollapsibleState.None);
        this.tooltip = `Execution #${id}`;
        this.contextValue = "executionItem";
        if (agentName) {
            this.description = agentName;
        }
    }
}