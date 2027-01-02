import * as vscode from "vscode";
export declare const API_BASE_URL = "http://127.0.0.1:8000";
export declare class ApiClient {
    private static readonly TOKEN_KEY;
    private token?;
    private readonly context;
    constructor(context: vscode.ExtensionContext);
    setToken(token: string): Promise<void>;
    getToken(): Promise<string | undefined>;
    get<T>(path: string): Promise<T>;
    post<T>(path: string, body: unknown): Promise<T>;
    delete<T>(path: string): Promise<T>;
}
//# sourceMappingURL=client.d.ts.map