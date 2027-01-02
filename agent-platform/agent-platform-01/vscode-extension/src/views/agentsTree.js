"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.AgentTreeItem = exports.AgentsTreeDataProvider = void 0;
const vscode = require("vscode");
class AgentsTreeDataProvider {
    _onDidChangeTreeData = new vscode.EventEmitter();
    onDidChangeTreeData = this._onDidChangeTreeData.event;
    api;
    constructor(api) {
        this.api = api;
    }
    refresh() {
        this._onDidChangeTreeData.fire(undefined);
    }
    async getChildren(parent) {
        if (parent) {
            return [];
        }
        try {
            const agents = await this.api.get("/agents");
            return agents.map(a => new AgentTreeItem(String(a.id), a.name));
        }
        catch (error) {
            vscode.window.showErrorMessage(`Failed to fetch agents: ${error}`);
            return [];
        }
    }
    async getTreeItem(element) {
        return element;
    }
}
exports.AgentsTreeDataProvider = AgentsTreeDataProvider;
class AgentTreeItem extends vscode.TreeItem {
    id;
    label;
    constructor(id, label) {
        super(label, vscode.TreeItemCollapsibleState.None);
        this.id = id;
        this.label = label;
        this.tooltip = `Agent ID: ${id}`;
        this.contextValue = "agentItem";
    }
}
exports.AgentTreeItem = AgentTreeItem;
//# sourceMappingURL=agentsTree.js.map