import * as vscode from "vscode";
import { ApiClient } from "../src/api/client";
import { runAgent } from "../src/commands/runAgent";

const mockApiClient = new ApiClient({
    secrets: {
        store: async () => {},
        get: async () => "",
    },
} as any);

describe("runAgent", () => {
    beforeEach(() => {
        // Mock fetch to return agents
        global.fetch = async () => {
            return {
                ok: true,
                json: async () => [
                    { id: 1, name: "Code Review Agent" },
                    { id: 2, name: "Issue Assistant" },
                ],
            };
        };
    });

    it("should start an execution with a selected agent", async () => {
        // @ts-ignore - mock vscode.window.showQuickPick
        vscode.window.showQuickPick = async () => ({
            label: "Code Review Agent",
            description: "Agent ID: 1",
            alwaysShow: true,
        });

        // @ts-ignore - mock vscode.window.showInputBox for prompt
        vscode.window.showInputBox = async () => "Create a PR";

        await runAgent(mockApiClient);

        // Check that post was called with correct parameters
        const calls = (global.fetch as jest.Mock).mock.calls;
        const lastCall = calls[calls.length - 1];
        expect(lastCall[0]).toBe("/executions");
        expect(lastCall[1].body).toEqual({
            agent_id: 1,
            prompt: "Create a PR",
        });
    });

    it("should handle cancelled agent selection", async () => {
        // @ts-ignore - mock vscode.window.showQuickPick
        vscode.window.showQuickPick = async () => undefined;

        await runAgent(mockApiClient);

        // Should not make any API calls if user cancels
        expect(global.fetch).not.toHaveBeenCalled();
    });

    it("should handle cancelled prompt", async () => {
        // @ts-ignore - mock vscode.window.showQuickPick
        vscode.window.showQuickPick = async () => ({
            label: "Code Review Agent",
            description: "Agent ID: 1",
            alwaysShow: true,
        });

        // @ts-ignore - mock vscode.window.showInputBox for prompt
        vscode.window.showInputBox = async () => undefined;

        await runAgent(mockApiClient);

        // Should not make API call if prompt is cancelled
        expect(global.fetch).not.toHaveBeenCalled();
    });
});