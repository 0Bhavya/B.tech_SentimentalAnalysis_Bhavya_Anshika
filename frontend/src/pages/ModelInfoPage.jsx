export default function ModelInfoPage() {
  return (
    <div className="space-y-4">
      <div className="card">
        <h2 className="text-xl font-semibold">Model Info</h2>
        <p className="mt-2 text-slate-300">
          The platform runs a startup-safe sentiment inference stack with Hinglish normalization and a resilient fallback
          model path to ensure uptime.
        </p>
      </div>
      <div className="card">
        <h3 className="font-semibold">Roadmap</h3>
        <ul className="mt-2 list-inside list-disc text-slate-300">
          <li>MuRIL fine-tuned sentiment model (lazy loaded)</li>
          <li>Multimodal CLIP-based fusion module</li>
          <li>Explainability with Grad-CAM and token attribution</li>
        </ul>
      </div>
    </div>
  );
}
