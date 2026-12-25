from mcp_client import execute_tool


def execute_action(state, action, client):
    result = execute_tool(client, action)

    if hasattr(result, "content") and result.content:
        return result.content[0].text

    return str(result)
