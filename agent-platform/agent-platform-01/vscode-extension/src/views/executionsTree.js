"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.ExecutionTreeItem = exports.ExecutionsTreeDataProvider = void 0;
const vscode = require("vscode");
class ExecutionsTreeDataProvider {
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
            const executions = await this.api.get("/executions");
            return executions.map(e => new ExecutionTreeItem(String(e.id), e.status, e.agent_name));
        }
        catch (error) {
            vscode.window.showErrorMessage(`Failed to fetch executions: ${error}`);
            return [];
        }
    }
    async getTreeItem(element) {
        return element;
    }
}
exports.ExecutionsTreeDataProvider = ExecutionsTreeDataProvider;
class ExecutionTreeItem extends vscode.TreeItem {
    id;
    label;
    agentName;
    constructor(id, label, agentName) {
        super(label, vscode.TreeItemCollapsibleState.None);
        this.id = id;
        this.label = label;
        this.agentName = agentName;
        this.tooltip = `Execution #${id}`;
        this.contextValue = "executionItem";
        if (agentName) {
            this.description = agentName;
        }
    }
}
exports.ExecutionTreeItem = ExecutionTreeItem;
//# sourceMappingURL=executionsTree.js.map