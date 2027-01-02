import * as vscode from "vscode";

export const API_BASE_URL = "http://127.0.0.1:8000";

export class ApiClient {
    private static readonly TOKEN_KEY = "agent-platform-token";

    private token?: string;
    private readonly context: vscode.ExtensionContext;

    constructor(context: vscode.ExtensionContext) {
        this.context = context;
    }

    async setToken(token: string) {
        this.token = token;
        await this.context.secrets.store(
            ApiClient.TOKEN_KEY,
            token
        );
    }

    async getToken(): Promise<string | undefined> {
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

    async get<T>(path: string): Promise<T> {
        const token = await this.getToken();
        const headers: Record<string, string> = {};
        if (token) {
            headers.Authorization = `Bearer ${token}`;
        }

        const response = await fetch(`${API_BASE_URL}${path}`, {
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

        return response.json() as Promise<T>;
    }

    async post<T>(path: string, body: unknown): Promise<T> {
        const token = await this.getToken();
        const headers: Record<string, string> = {};
        if (token) {
            headers.Authorization = `Bearer ${token}`;
        }
        headers["Content-Type"] = "application/json";

        const response = await fetch(`${API_BASE_URL}${path}`, {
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

        return response.json() as Promise<T>;
    }

    async delete<T>(path: string): Promise<T> {
        const token = await this.getToken();
        const headers: Record<string, string> = {};
        if (token) {
            headers.Authorization = `Bearer ${token}`;
        }

        const response = await fetch(`${API_BASE_URL}${path}`, {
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

        return response.json() as Promise<T>;
    }
}