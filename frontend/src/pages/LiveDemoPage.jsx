import { useState } from "react";
import CodeSwitchVisualizer from "../components/CodeSwitchVisualizer";
import ConfidenceBar from "../components/ConfidenceBar";
import TokenImportancePanel from "../components/TokenImportancePanel";
import { predictMultimodal, predictText } from "../services/api";

export default function LiveDemoPage() {
  const [text, setText] = useState("ye product bahut acha hai and quality is good");
  const [image, setImage] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const analyze = async () => {
    setLoading(true);
    setError("");
    try {
      const data = image ? await predictMultimodal(text, image) : await predictText(text);
      setResult(data);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="grid gap-4 md:grid-cols-2">
      <section className="card space-y-3">
        <h2 className="text-xl font-semibold">Live Multimodal Demo</h2>
        <textarea
          className="h-36 w-full rounded border border-slate-700 bg-slate-950 p-2"
          value={text}
          onChange={(e) => setText(e.target.value)}
        />
        <input type="file" accept="image/*" onChange={(e) => setImage(e.target.files?.[0] || null)} />
        <button
          onClick={analyze}
          disabled={loading || !text.trim()}
          className="rounded bg-indigo-600 px-4 py-2 text-white disabled:opacity-50"
        >
          {loading ? "Analyzing..." : "Analyze"}
        </button>
        {error && <p className="text-red-400">{error}</p>}
      </section>

      <section className="space-y-4">
        <div className="card">
          <h3 className="font-medium">Prediction</h3>
          <p className="mt-2 text-lg">
            Sentiment: <span className="font-semibold uppercase">{result?.sentiment || "-"}</span>
          </p>
        </div>
        <ConfidenceBar confidence={result?.confidence || 0} />
        <TokenImportancePanel tokenWeights={result?.token_weights || []} />
      </section>

      <div className="md:col-span-2">
        <CodeSwitchVisualizer tokenWeights={result?.token_weights || []} />
      </div>

      {result?.gradcam_url && (
        <div className="card md:col-span-2">
          <h3 className="mb-2 font-medium">Grad-CAM Overlay</h3>
          <img src={`http://localhost:8000${result.gradcam_url}`} alt="gradcam" className="max-h-96 rounded" />
        </div>
      )}
    </div>
  );
}
