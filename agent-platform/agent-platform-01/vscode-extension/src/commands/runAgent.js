"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.runAgent = runAgent;
const vscode = require("vscode");
async function runAgent(api) {
    // First, get the list of available agents
    let agentId;
    try {
        const agents = await api.get("/agents");
        if (!agents || agents.length === 0) {
            vscode.window.showInformationMessage("No agents available.");
            return;
        }
        // Show quick pick for agent selection
        const agentOptions = agents.map(a => ({
            label: a.name,
            description: `Agent ID: ${a.id}`,
            alwaysShow: true,
        }));
        const selected = await vscode.window.showQuickPick(agentOptions, {
            placeHolder: "Select an agent",
        });
        if (!selected) {
            return;
        }
        agentId = selected.description?.replace("Agent ID: ", "") || "";
    }
    catch (error) {
        vscode.window.showErrorMessage(`Failed to fetch agents: ${error}`);
        return;
    }
    if (!agentId) {
        vscode.window.showInformationMessage("No agent selected.");
        return;
    }
    // Get the prompt from the user
    const prompt = await vscode.window.showInputBox({
        prompt: "What should the agent do?",
        placeHolder: "Enter your prompt...",
    });
    if (!prompt) {
        return;
    }
    try {
        const execution = await api.post("/executions", {
            agent_id: Number(agentId),
            prompt,
        });
        vscode.window.showInformationMessage(`Execution started: #${execution.id}`);
    }
    catch (error) {
        vscode.window.showErrorMessage(`Failed to start execution: ${error}`);
    }
}
//# sourceMappingURL=runAgent.js.map