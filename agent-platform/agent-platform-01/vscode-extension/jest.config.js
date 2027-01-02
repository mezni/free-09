/** @type {import('jest').Config} */
module.exports = {
    preset: "ts-jest",
    testEnvironment: "node",
    rootDir: "/home/dali/WORK/agent-platform/vscode-extension",
    moduleDirectories: ["node_modules", "src", "tests"],
    testMatch: ["**/tests/**/*.test.ts", "**/src/**/*.test.ts"],
    moduleNameMapper: {
        "^.+\\.tsx?$": "<rootDir>/src/ts-jest.transform.js",
        "^vscode$": "<rootDir>/node_modules/@types/vscode/index.d.ts",
        "^\\.\\./src/(.*)$": "<rootDir>/src/$1",
        "^\\.\\./commands/(.*)$": "<rootDir>/src/commands/$1",
    },
    transform: {
        "^.+\\.ts?$": "ts-jest",
    },
};