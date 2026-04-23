export default function AboutPage() {
  return (
    <div className="space-y-4">
      <div className="card">
        <h2 className="text-xl font-semibold">About This Research System</h2>
        <p className="mt-2 text-sm text-slate-300">
          This project implements a publishable Hinglish multimodal sentiment architecture with MuRIL/HiNG-BERT text
          modeling, CLIP visual encoding, cross-modal bidirectional attention fusion, and explainability outputs.
        </p>
      </div>
      <div className="card text-sm">
        <p>GitHub: <a className="text-indigo-300 underline" href="https://github.com/" target="_blank" rel="noreferrer">Repository Link</a></p>
        <p className="mt-2">Paper: <a className="text-indigo-300 underline" href="https://arxiv.org/" target="_blank" rel="noreferrer">Research Draft Placeholder</a></p>
      </div>
    </div>
  );
}
