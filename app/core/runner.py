import re
from dataclasses import dataclass
from typing import Optional

@dataclass
class ErrorContext:
    file: str
    line: int
    message: str
    snippet: str

def parse_logs(logs: str) -> Optional[ErrorContext]:
    pattern = re.compile(
        r"(?P<file>[\w\-\./\\]+\.(?:ts|tsx|js|jsx|py|go|rs|java|c|cpp))"  
        r"[:\(](?P<line>\d+)[\):]"                                        
        r"(?:\d+:)?\s+"                                                   
        r"(?P<msg>.*)",                                                   
        re.IGNORECASE
    )

    lines = logs.splitlines()

    for i, line in enumerate(lines):
        match = pattern.search(line)
        if not match:
            continue

        data = match.groupdict()
        
        start = i
        end = min(len(lines), i + 6)
        context_snippet = "\n".join(lines[start:end])

        return ErrorContext(
            file=data["file"],
            line=int(data["line"]),
            message=data["msg"].strip(),
            snippet=context_snippet
        )

    return None