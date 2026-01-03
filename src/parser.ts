interface ErrorContext {
  filePath: string;
  line: number;
  message: string;
  fullLogSnippet: string;
}

export function parseLogs(logs: string): ErrorContext | null {
  // Regex for standard TSC error format

  const tsErrorRegex = /([a-zA-Z0-9_\-./\\]+\.ts)\((\d+),\d+\):\s+(error\s+TS\d+:\s+.*)/;
  
  const match = logs.match(tsErrorRegex);
  
  if (!match) return null;

  return {
    filePath: match[1],
    line: parseInt(match[2]),
    message: match[3],
    // or grab context around it
    fullLogSnippet: match[0]
  };
}