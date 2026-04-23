const BASE = "http://localhost:8000";

export async function predictText(text) {
  const res = await fetch(`${BASE}/predict/text`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text })
  });
  if (!res.ok) throw new Error("Text prediction failed");
  return res.json();
}

export async function uploadDataset(file) {
  const formData = new FormData();
  formData.append("file", file);
  const res = await fetch(`${BASE}/upload-dataset`, {
    method: "POST",
    body: formData
  });
  if (!res.ok) {
    const message = await res.text();
    throw new Error(`Upload failed: ${message}`);
  }
  return res.json();
}

export async function fetchAnalytics() {
  const res = await fetch(`${BASE}/analytics`);
  if (!res.ok) throw new Error("Failed to load analytics");
  return res.json();
}
