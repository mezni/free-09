"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
const client_1 = require("../src/api/client");
describe("Integration: ApiClient", () => {
    it("should store and retrieve token from secrets", async () => {
        const api = new client_1.ApiClient({
            secrets: {
                store: async () => { },
                get: async () => "test-token-123",
            },
        });
        await api.setToken("test-token-123");
        const token = await api.getToken();
        expect(token).toBe("test-token-123");
    });
    it("should handle 401 errors gracefully", async () => {
        const api = new client_1.ApiClient({
            secrets: {
                store: async () => { },
                get: async () => "",
            },
        });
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
        const api = new client_1.ApiClient({
            secrets: {
                store: async () => { },
                get: async () => "",
            },
        });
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
//# sourceMappingURL=extension.test.js.map