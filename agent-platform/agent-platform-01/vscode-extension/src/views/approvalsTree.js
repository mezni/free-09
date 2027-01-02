"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.ApprovalTreeItem = exports.ApprovalsTreeDataProvider = void 0;
const vscode = require("vscode");
class ApprovalsTreeDataProvider {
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
            const approvals = await this.api.get("/approvals");
            return approvals.map(a => new ApprovalTreeItem(String(a.id), a.status, String(a.execution_id)));
        }
        catch (error) {
            vscode.window.showErrorMessage(`Failed to fetch approvals: ${error}`);
            return [];
        }
    }
    async getTreeItem(element) {
        return element;
    }
}
exports.ApprovalsTreeDataProvider = ApprovalsTreeDataProvider;
class ApprovalTreeItem extends vscode.TreeItem {
    id;
    label;
    executionId;
    constructor(id, label, executionId) {
        super(label, vscode.TreeItemCollapsibleState.None);
        this.id = id;
        this.label = label;
        this.executionId = executionId;
        this.tooltip = `Approval #${id}`;
        this.contextValue = "approvalItem";
        if (executionId) {
            this.description = `Execution #${executionId}`;
        }
    }
}
exports.ApprovalTreeItem = ApprovalTreeItem;
//# sourceMappingURL=approvalsTree.js.map