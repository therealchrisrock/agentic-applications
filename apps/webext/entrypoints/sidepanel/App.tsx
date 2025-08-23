import { sendMessage, onMessage } from "@agentic-applications/webext-bridge/sidepanel";
import { useEffect, useState } from "react";
import { Dashboard } from "./components/Dashboard";
import { JobAnalysis } from "./components/JobAnalysis";
import { QuickApply } from "./components/QuickApply";
import { ResumeMatch } from "./components/ResumeMatch";
import { AuthManager } from "./components/AuthManager";
import { useRouter } from "./hooks/useRouter";

interface AuthState {
  isAuthenticated: boolean;
  user: { id: string; email: string; name?: string } | null;
  token: string | null;
}

function App() {
  const [_status, setStatus] = useState("Ready");
  const [authState, setAuthState] = useState<AuthState>({
    isAuthenticated: false,
    user: null,
    token: null,
  });
  const [authLoading, setAuthLoading] = useState(true);
  const { currentView, navigate, isLoading } = useRouter();

  useEffect(() => {
    // Notify background that sidepanel is ready
    sendMessage("sidepanel-ready", {}, "background").catch(console.error);

    // Listen for messages from background script
    const unsubscribeStatus = onMessage("status-update", (message) => {
      const data = message.data as { status: string };
      setStatus(data.status);
    });

    // Listen for tab info updates
    const unsubscribeTabInfo = onMessage("tab-info", (message) => {
      const data = message.data as { url: string; title: string; id: number };
      console.log('Current tab info:', data);
    });

    const unsubscribeTabUpdated = onMessage("tab-updated", (message) => {
      const data = message.data as { url: string; title: string; id: number };
      console.log('Tab updated:', data);
    });

    const unsubscribeTabActivated = onMessage("tab-activated", (message) => {
      const data = message.data as { url: string; title: string; id: number };
      console.log('Tab activated:', data);
    });

    return () => {
      unsubscribeStatus();
      unsubscribeTabInfo();
      unsubscribeTabUpdated();
      unsubscribeTabActivated();
    };
  }, []);

  const handleAuthChange = (newAuthState: AuthState) => {
    setAuthState(newAuthState);
    setAuthLoading(false);
  };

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
        return <Dashboard onNavigate={navigate} user={authState.user} />;
      case 'job-analysis':
        return <JobAnalysis onNavigate={navigate} />;
      case 'quick-apply':
        return <QuickApply onNavigate={navigate} />;
      case 'resume-match':
        return <ResumeMatch onNavigate={navigate} />;
      default:
        return <Dashboard onNavigate={navigate} user={authState.user} />;
    }
  };

  // Show loading state while storage is being loaded
  if (isLoading || authLoading) {
    return (
      <div className="w-full h-screen bg-background text-foreground flex items-center justify-center">
        <div className="text-sm text-muted-foreground">Loading...</div>
      </div>
    );
  }

  // Show auth screen if not authenticated
  if (!authState.isAuthenticated) {
    return (
      <div className="w-80 h-screen bg-background text-foreground flex flex-col">
        {/* Extension Header */}
        <div className="p-4 border-b border-border bg-card">
          <div className="flex items-center justify-center">
            <div className="flex items-center space-x-2">
              <div className="w-8 h-8 bg-primary rounded-md flex items-center justify-center">
                <span className="text-primary-foreground font-bold text-sm">AI</span>
              </div>
              <span className="text-lg font-bold text-foreground">Agent CV</span>
            </div>
          </div>
        </div>

        {/* Auth Content */}
        <div className="flex-1 p-4 flex items-center justify-center">
          <div className="w-full max-w-sm">
            <AuthManager onAuthChange={handleAuthChange} />
          </div>
        </div>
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
