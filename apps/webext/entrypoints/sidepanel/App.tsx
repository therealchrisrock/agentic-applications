import { Button } from "@agentic-applications/ui";
import { sendMessage, onMessage } from "@agentic-applications/webext-bridge/sidepanel";
import { useEffect, useState } from "react";

function App() {
  const [status, setStatus] = useState("Ready");

  useEffect(() => {
    // Listen for messages from background script
    const unsubscribe = onMessage("status-update", (message) => {
      const data = message.data as { status: string };
      setStatus(data.status);
    });

    return unsubscribe;
  }, []);

  const handleAnalyzeJob = async () => {
    try {
      setStatus("Analyzing...");
      const response = await sendMessage("analyze-job", { url: window.location.href }, "background");
      const result = response as { result: string };
      setStatus(`Analysis complete: ${result.result}`);
    } catch (error) {
      setStatus("Analysis failed");
    }
  };

  const handleQuickApply = async () => {
    try {
      setStatus("Applying...");
      await sendMessage("quick-apply", { jobData: "sample data" }, "background");
      setStatus("Application submitted");
    } catch (error) {
      setStatus("Application failed");
    }
  };

  return (
    <div className="min-h-screen w-full p-6 bg-background text-foreground">
      <h1 className="text-2xl font-bold mb-6 text-center">
        AI Resume Generator Extension
      </h1>
      <div className="mb-4 p-3 bg-muted rounded-md text-center">
        Status: {status}
      </div>
      <div className="space-y-4">
        <Button className="w-full" onClick={handleAnalyzeJob}>
          Analyze Job Posting
        </Button>
        <Button variant="secondary" className="w-full" onClick={handleQuickApply}>
          Quick Apply
        </Button>
        <Button variant="outline" className="w-full">
          Open Web App
        </Button>
        <Button variant="ghost" className="w-full">
          Settings
        </Button>
      </div>
    </div>
  );
}

export default App;
