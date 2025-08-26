'use client';

interface LogConsoleProps {
  logs: string[];
}

export function LogConsole({ logs }: LogConsoleProps) {
  return (
    <div className="bg-gray-900 text-green-400 rounded-lg p-4">
      <h3 className="text-white mb-2 font-mono text-sm font-semibold">
        🖥️ Console Logs
      </h3>
      <div className="font-mono text-xs space-y-1 max-h-64 overflow-y-auto">
        {logs.length === 0 ? (
          <div className="text-gray-500">No logs yet...</div>
        ) : (
          logs.map((log, idx) => (
            <div key={idx} className="whitespace-pre-wrap">
              {log}
            </div>
          ))
        )}
      </div>
    </div>
  );
}