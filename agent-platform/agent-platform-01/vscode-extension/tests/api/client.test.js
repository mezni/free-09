"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
const client_1 = require("../src/api/client");
describe("ApiClient", () => {
    let api;
    const mockContext = {
        secrets: {
            store: async () => { },
            get: async () => "",
        },
    };
    beforeEach(() => {
        api = new client_1.ApiClient(mockContext);
    });
    describe("get", () => {
        it("should throw error for 401", async () => {
            // @ts-ignore - mock fetch
            global.fetch = async () => {
                return {
                    ok: false,
                    status: 401,
                };
            };
            await expect(api.get("/test")).rejects.toThrow("Authentication error");
        });
        it("should throw error for 403", async () => {
            // @ts-ignore - mock fetch
            global.fetch = async () => {
                return {
                    ok: false,
                    status: 403,
                };
            };
            await expect(api.get("/test")).rejects.toThrow("Forbidden");
        });
        it("should succeed on ok response", async () => {
            // @ts-ignore - mock fetch
            global.fetch = async () => {
                return {
                    ok: true,
                    json: async () => ({ result: "success" }),
                };
            };
            const result = await api.get("/test");
            expect(result).toEqual({ result: "success" });
        });
    });
    describe("post", () => {
        it("should throw error for 401", async () => {
            // @ts-ignore - mock fetch
            global.fetch = async () => {
                return {
                    ok: false,
                    status: 401,
                };
            };
            await expect(api.post("/test", {})).rejects.toThrow("Authentication error");
        });
        it("should succeed on ok response", async () => {
            // @ts-ignore - mock fetch
            global.fetch = async () => {
                return {
                    ok: true,
                    json: async () => ({ id: 123 }),
                };
            };
            const result = await api.post("/test", { key: "value" });
            expect(result).toEqual({ id: 123 });
        });
    });
    describe("delete", () => {
        it("should throw error for 401", async () => {
            // @ts-ignore - mock fetch
            global.fetch = async () => {
                return {
                    ok: false,
                    status: 401,
                };
            };
            await expect(api.delete("/test")).rejects.toThrow("Authentication error");
        });
        it("should succeed on ok response", async () => {
            // @ts-ignore - mock fetch
            global.fetch = async () => {
                return {
                    ok: true,
                    json: async () => ({ success: true }),
                };
            };
            const result = await api.delete("/test");
            expect(result).toEqual({ success: true });
        });
    });
});
//# sourceMappingURL=client.test.js.map