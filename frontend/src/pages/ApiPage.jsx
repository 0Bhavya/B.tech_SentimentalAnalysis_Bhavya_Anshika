export default function ApiPage() {
  return (
    <div className="space-y-4">
      <div className="card">
        <h2 className="text-xl font-semibold">API Usage</h2>
        <p className="text-sm text-slate-400">
          Interactive docs:{" "}
          <a className="text-indigo-300 underline" href="http://localhost:8000/docs" target="_blank" rel="noreferrer">
            http://localhost:8000/docs
          </a>
        </p>
      </div>
      <div className="card">
        <h3 className="font-medium">cURL</h3>
        <pre className="mt-2 overflow-x-auto text-xs text-slate-300">
{`curl -X POST http://localhost:8000/predict/text \\
  -H "Content-Type: application/json" \\
  -d '{"text":"ye product bahut acha hai"}'`}
        </pre>
      </div>
      <div className="card">
        <h3 className="font-medium">Python</h3>
        <pre className="mt-2 overflow-x-auto text-xs text-slate-300">
{`import requests
res = requests.post(
  "http://localhost:8000/predict/text",
  json={"text": "ye product bahut acha hai"}
)
print(res.json())`}
        </pre>
      </div>
    </div>
  );
}
