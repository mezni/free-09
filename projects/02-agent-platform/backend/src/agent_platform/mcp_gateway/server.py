from agent_platform.mcp_gateway.tools import build_mcp_server

mcp = build_mcp_server()


def main() -> None:
    # STDIO is the transport used by the local VS Code MCP client.
    # Do not print application logs to stdout: stdout carries MCP messages.
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
