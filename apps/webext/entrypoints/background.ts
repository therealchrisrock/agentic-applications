import { onMessage, sendMessage } from "@agentic-applications/webext-bridge/background";

export default defineBackground(() => {
  console.log('Background script initialized', { id: browser.runtime.id });

  // Handle analyze job requests from sidepanel
  onMessage("analyze-job", async (message) => {
    console.log('Analyzing job posting:', message.data);
    
    // Simulate job analysis
    await new Promise(resolve => setTimeout(resolve, 2000));
    
    // Send status update to sidepanel
    sendMessage("status-update", { status: "Job analysis complete" }, "sidepanel");
    
    return { result: "Job requirements extracted successfully" };
  });

  // Handle quick apply requests from sidepanel  
  onMessage("quick-apply", async (message) => {
    console.log('Quick apply requested:', message.data);
    
    // Simulate application process
    await new Promise(resolve => setTimeout(resolve, 1500));
    
    // Send status update to sidepanel
    sendMessage("status-update", { status: "Application submitted successfully" }, "sidepanel");
    
    return { success: true };
  });

  console.log('Background message handlers registered');
});
