import { sendMessage, onMessage } from "@agentic-applications/webext-bridge/sidepanel";
import { useEffect, useState } from "react";
import { Dashboard } from "./components/Dashboard";
import { JobAnalysis } from "./components/JobAnalysis";
import { QuickApply } from "./components/QuickApply";
import { ResumeMatch } from "./components/ResumeMatch";
import { useRouter } from "./hooks/useRouter";

function App() {
  const [_status, setStatus] = useState("Ready");
  const { currentView, navigate, isLoading } = useRouter();

  useEffect(() => {
    // Listen for messages from background script
    const unsubscribe = onMessage("status-update", (message) => {
      const data = message.data as { status: string };
      setStatus(data.status);
    });

    return unsubscribe;
  }, []);

  const _handleAnalyzeJob = async () => {
    try {
      setStatus("Analyzing...");
      const response = await sendMessage("analyze-job", { url: window.location.href }, "background");
      const result = response as { result: string };
      setStatus(`Analysis complete: ${result.result}`);
    } catch {
      setStatus("Analysis failed");
    }
  };

  const _handleQuickApply = async () => {
    try {
      setStatus("Applying...");
      await sendMessage("quick-apply", { jobData: "sample data" }, "background");
      setStatus("Application submitted");
    } catch {
      setStatus("Application failed");
    }
  };

  const renderView = () => {
    switch (currentView) {
      case 'dashboard':
        return <Dashboard onNavigate={navigate} />;
      case 'job-analysis':
        return <JobAnalysis onNavigate={navigate} />;
      case 'quick-apply':
        return <QuickApply onNavigate={navigate} />;
      case 'resume-match':
        return <ResumeMatch onNavigate={navigate} />;
      default:
        return <Dashboard onNavigate={navigate} />;
    }
  };

  // Show loading state while storage is being loaded
  if (isLoading) {
    return (
      <div className="w-full h-screen bg-background text-foreground flex items-center justify-center">
        <div className="text-sm text-muted-foreground">Loading...</div>
      </div>
    );
  }

  return (
    <div className="w-full h-screen bg-background text-foreground">
      {renderView()}
    </div>
  );
}

export default App;
