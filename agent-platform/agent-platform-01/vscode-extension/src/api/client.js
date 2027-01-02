"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.ApiClient = exports.API_BASE_URL = void 0;
exports.API_BASE_URL = "http://127.0.0.1:8000";
class ApiClient {
    static TOKEN_KEY = "agent-platform-token";
    token;
    context;
    constructor(context) {
        this.context = context;
    }
    async setToken(token) {
        this.token = token;
        await this.context.secrets.store(ApiClient.TOKEN_KEY, token);
    }
    async getToken() {
        if (this.token) {
            return this.token;
        }
        const stored = await this.context.secrets.get(ApiClient.TOKEN_KEY);
        if (stored) {
            this.token = stored;
            return stored;
        }
        return undefined;
    }
    async get(path) {
        const token = await this.getToken();
        const headers = {};
        if (token) {
            headers.Authorization = `Bearer ${token}`;
        }
        const response = await fetch(`${exports.API_BASE_URL}${path}`, {
            headers,
        });
        if (!response.ok) {
            if (response.status === 401) {
                throw new Error(`Authentication error: ${response.status}`);
            }
            if (response.status === 403) {
                throw new Error(`Forbidden: ${response.status}`);
            }
            throw new Error(`API error: ${response.status}`);
        }
        return response.json();
    }
    async post(path, body) {
        const token = await this.getToken();
        const headers = {};
        if (token) {
            headers.Authorization = `Bearer ${token}`;
        }
        headers["Content-Type"] = "application/json";
        const response = await fetch(`${exports.API_BASE_URL}${path}`, {
            method: "POST",
            headers,
            body: JSON.stringify(body),
        });
        if (!response.ok) {
            if (response.status === 401) {
                throw new Error(`Authentication error: ${response.status}`);
            }
            if (response.status === 403) {
                throw new Error(`Forbidden: ${response.status}`);
            }
            throw new Error(`API error: ${response.status}`);
        }
        return response.json();
    }
    async delete(path) {
        const token = await this.getToken();
        const headers = {};
        if (token) {
            headers.Authorization = `Bearer ${token}`;
        }
        const response = await fetch(`${exports.API_BASE_URL}${path}`, {
            method: "DELETE",
            headers,
        });
        if (!response.ok) {
            if (response.status === 401) {
                throw new Error(`Authentication error: ${response.status}`);
            }
            if (response.status === 403) {
                throw new Error(`Forbidden: ${response.status}`);
            }
            throw new Error(`API error: ${response.status}`);
        }
        return response.json();
    }
}
exports.ApiClient = ApiClient;
//# sourceMappingURL=client.js.map