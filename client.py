import asyncio
import ollama
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import sys


MODEL = "qwen3:14b"

async def run_mcp_ollama_chat(task: str):
    server_params = StdioServerParameters(command="python", args=["server.py"])
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # 1. Pobierz narzędzia z serwera MCP i sformatuj je dla Ollamy
            mcp_tools = await session.list_tools()
            print("mcp_tools:", mcp_tools)
            ollama_tools = [
                {
                    'type': 'function',
                    'function': {
                        'name': tool.name,
                        'description': tool.description,
                        'parameters': tool.inputSchema,
                    },
                }
                for tool in mcp_tools.tools
            ]
            print("ollama_tools:", ollama_tools)

            # 2. Zadaj pytanie użytkownika
            messages = [{'role': 'user', 'content': task}]

            # 3. Wyślij do Ollamy (model musi wspierać Tools, np. llama3.1, mistral, llama3.2)
            response = ollama.chat(
                model=MODEL,
                messages=messages,
                tools=ollama_tools,
            )
            print("response:", response.message)

            # 4. Sprawdź, czy model chce użyć narzędzia
            if response.get('message', {}).get('tool_calls'):
                for tool_call in response['message']['tool_calls']:
                    tool_name = tool_call['function']['name']
                    arguments = tool_call['function']['arguments']
                    
                    print(f"🤖 Model wywołuje MCP: {tool_name}({arguments})")

                    # WYKONANIE NA SERWERZE MCP
                    result = await session.call_tool(tool_name, arguments)
                    
                    # Dodaj odpowiedź narzędzia do historii rozmowy
                    messages.append(response['message'])
                    messages.append({
                        'role': 'tool',
                        'content': str(result.content),
                    })

                # 5. Wyślij wszystko jeszcze raz do Ollamy po finalną odpowiedź
                final_response = ollama.chat(model=MODEL, messages=messages)
                print(f"🌟 Odpowiedź AI: {final_response['message']['content']}")
            else:
                print(f"🌟 Odpowiedź AI (bez narzędzi): {response['message']['content']}")

if __name__ == "__main__":
    task = input("Wprowadź zadanie: ")
    asyncio.run(run_mcp_ollama_chat(task))