import os
import json
import logging
from openai import OpenAI
from app.core.parser import ErrorContext
from app.core.tools import read_file, write_file

logger = logging.getLogger(__name__)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read file content to inspect code.",
            "parameters": {
                "type": "object",
                "properties": {"file_path": {"type": "string"}},
                "required": ["file_path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Overwrite file with fixed code.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string"},
                    "content": {"type": "string"}
                },
                "required": ["file_path", "content"]
            }
        }
    }
]

def generate_fix(error_ctx: ErrorContext, repo_path: str) -> str:    
    messages = [
        {"role": "system", "content": "You are a CI/CD Repair Agent. Fix the build error. Use read_file to see code, write_file to fix it."},
        {"role": "user", "content": f"Build Failed: {error_ctx.message} in {error_ctx.file}:{error_ctx.line}\nContext:\n{error_ctx.snippet}"}
    ]

    tool_map = {
        "read_file": lambda args: read_file(repo_path, args["file_path"]),
        "write_file": lambda args: write_file(repo_path, args["file_path"], args["content"])
    }

    for _ in range(3):
        response = client.chat.completions.create(
            model="gpt-4-turbo-preview",
            messages=messages,
            tools=TOOLS_SCHEMA,
            tool_choice="auto"
        )
        
        msg = response.choices[0].message
        messages.append(msg)

        if not msg.tool_calls:
            return msg.content or "Agent finished."

        for tool in msg.tool_calls:
            logger.info(f"🔧 Agent calling {tool.function.name}")
            args = json.loads(tool.function.arguments)
            
            if tool.function.name in tool_map:
                result = tool_map[tool.function.name](args)
            else:
                result = "Error: Tool not found."

            messages.append({
                "role": "tool",
                "tool_call_id": tool.id,
                "content": result
            })

    return "Max turns reached."