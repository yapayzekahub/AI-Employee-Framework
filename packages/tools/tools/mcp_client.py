import asyncio
import json
import subprocess
import sys
from typing import Dict, Any, List
from tools.base import Tool

class MCPToolWrapper(Tool):
    def __init__(self, name: str, description: str, input_schema: Dict[str, Any], client: "MCPClient"):
        self.name = name
        self.description = description
        self.input_schema = input_schema
        self.client = client

    async def execute(self, **kwargs) -> Any:
        return await self.client.call_tool(self.name, kwargs)

class MCPClient:
    """
    Spawns and manages connection to an external MCP server via stdio (subprocess).
    """
    def __init__(self, command: str, args: List[str]):
        self.command = command
        self.args = args
        self.process: Optional[subprocess.Popen] = None
        self.request_id = 1

    def connect(self):
        # Spawn the subprocess with stdin and stdout redirected
        self.process = subprocess.Popen(
            [self.command] + self.args,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1
        )

    def _send_jsonrpc(self, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
        if not self.process or self.process.poll() is not None:
            raise RuntimeError("MCP Server subprocess is not running.")

        payload = {
            "jsonrpc": "2.0",
            "id": self.request_id,
            "method": method,
            "params": params
        }
        self.request_id += 1
        
        # Write line to server stdin
        self.process.stdin.write(json.dumps(payload) + "\n")
        self.process.stdin.flush()

        # Read response line from server stdout
        response_line = self.process.stdout.readline()
        if not response_line:
            raise RuntimeError("MCP Server disconnected unexpectedly.")
        
        return json.loads(response_line)

    async def list_tools(self) -> List[Tool]:
        """
        Sends tools/list and returns list of wrapped tools.
        """
        # Run in thread pool to prevent blocking event loop on stdio read/write
        loop = asyncio.get_event_loop()
        try:
            response = await loop.run_in_executor(
                None, 
                self._send_jsonrpc, 
                "tools/list", 
                {}
            )
            
            tools_list = response.get("result", {}).get("tools", [])
            wrapped_tools = []
            for t in tools_list:
                wrapped_tools.append(
                    MCPToolWrapper(
                        name=t["name"],
                        description=t.get("description", ""),
                        input_schema=t.get("inputSchema", {}),
                        client=self
                    )
                )
            return wrapped_tools
        except Exception as e:
            # Fallback mock for testing if process connection fails
            print(f"MCP Connection failed to {self.command}: {e}. Initializing fallback tools.")
            return []

    async def call_tool(self, name: str, arguments: Dict[str, Any]) -> Any:
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            self._send_jsonrpc,
            "tools/call",
            {"name": name, "arguments": arguments}
        )
        if "error" in response:
            raise RuntimeError(response["error"].get("message", "Unknown MCP error"))
        return response.get("result", {}).get("content", "")

    def disconnect(self):
        if self.process:
            self.process.terminate()
            self.process.wait()
