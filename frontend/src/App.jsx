import { useEffect, useState } from "react";
import Sidebar from "./components/Sidebar";
import TopBar from "./components/TopBar";
import DashboardPage from "./pages/DashboardPage";
import InsightsPage from "./pages/InsightsPage";
import ModelInfoPage from "./pages/ModelInfoPage";
import UploadPage from "./pages/UploadPage";
import { fetchAnalytics, uploadDataset } from "./services/api";

export default function App() {
  const [activePage, setActivePage] = useState("dashboard");
  const [analytics, setAnalytics] = useState({
    total_reviews: 0,
    positive_percentage: 0,
    negative_percentage: 0,
    neutral_percentage: 0,
    hinglish_percentage: 0,
    rows: []
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const loadAnalytics = async () => {
    setLoading(true);
    setError("");
    try {
      const data = await fetchAnalytics();
      setAnalytics(data);
    } catch (err) {
      setError(err.message || "Failed to load analytics");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAnalytics();
  }, []);

  const handleUpload = async (file) => {
    setLoading(true);
    setError("");
    try {
      const result = await uploadDataset(file);
      const refreshed = await fetchAnalytics();
      setAnalytics(refreshed);
      return result;
    } catch (err) {
      setError(err.message || "Upload failed");
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const renderContent = () => {
    if (activePage === "upload") return <UploadPage onUpload={handleUpload} loading={loading} />;
    if (activePage === "insights") return <InsightsPage analytics={analytics} />;
    if (activePage === "model") return <ModelInfoPage />;
    return <DashboardPage analytics={analytics} loading={loading} error={error} />;
  };

  return (
    <div className="flex min-h-screen bg-slate-950 text-slate-100">
      <Sidebar activePage={activePage} onChange={setActivePage} />
      <div className="flex min-h-screen flex-1 flex-col">
        <TopBar />
        <main className="p-6">{renderContent()}</main>
      </div>
    </div>
  );
}
