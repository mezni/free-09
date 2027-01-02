import * as vscode from "vscode";
import { ApiClient } from "../src/api/client";

describe("Integration: ApiClient", () => {
    it("should store and retrieve token from secrets", async () => {
        const api = new ApiClient({
            secrets: {
                store: async () => {},
                get: async () => "test-token-123",
            },
        } as any);

        await api.setToken("test-token-123");
        const token = await api.getToken();

        expect(token).toBe("test-token-123");
    });

    it("should handle 401 errors gracefully", async () => {
        const api = new ApiClient({
            secrets: {
                store: async () => {},
                get: async () => "",
            },
        } as any);

        // @ts-ignore - mock fetch
        global.fetch = async () => {
            return {
                ok: false,
                status: 401,
            };
        };

        await expect(api.get("/test")).rejects.toThrow("Authentication error");
    });

    it("should handle 403 errors gracefully", async () => {
        const api = new ApiClient({
            secrets: {
                store: async () => {},
                get: async () => "",
            },
        } as any);

        // @ts-ignore - mock fetch
        global.fetch = async () => {
            return {
                ok: false,
                status: 403,
            };
        };

        await expect(api.get("/test")).rejects.toThrow("Forbidden");
    });
});