import { useRef, useState } from "react";

export default function UploadPage({ onUpload, loading }) {
  const inputRef = useRef(null);
  const [selectedFile, setSelectedFile] = useState(null);
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");

  const upload = async () => {
    if (!selectedFile) return;
    setError("");
    try {
      const data = await onUpload(selectedFile);
      setStatus(`Processed ${data.processed_reviews}/${data.total_reviews} reviews successfully.`);
    } catch (err) {
      setError(err.message || "Upload failed");
      setStatus("");
    }
  };

  return (
    <div className="space-y-4">
      <div className="card">
        <h2 className="text-xl font-semibold">Upload Dataset</h2>
        <p className="mt-1 text-sm text-slate-400">
          Upload a CSV with a `review` column (or any text column). Hinglytics AI will analyze sentiment in bulk.
        </p>
      </div>
      <div className="card space-y-3">
        <div
          className="cursor-pointer rounded-lg border-2 border-dashed border-slate-700 p-8 text-center hover:border-indigo-500"
          onClick={() => inputRef.current?.click()}
        >
          <p className="text-slate-200">{selectedFile ? selectedFile.name : "Drag & drop or click to choose CSV"}</p>
        </div>
        <input
          ref={inputRef}
          type="file"
          accept=".csv"
          className="hidden"
          onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
        />
        <button
          onClick={upload}
          disabled={!selectedFile || loading}
          className="rounded-lg bg-indigo-600 px-4 py-2 font-semibold text-white disabled:opacity-50"
        >
          {loading ? "Analyzing..." : "Upload & Analyze"}
        </button>
        {status && <p className="text-green-300">{status}</p>}
        {error && <p className="text-red-300">{error}</p>}
      </div>
    </div>
  );
}
