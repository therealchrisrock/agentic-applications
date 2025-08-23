import { onMessage, sendMessage } from "@agentic-applications/webext-bridge/background";

export default defineBackground(() => {
  console.log('Background script initialized', { id: browser.runtime.id });

  // Set up sidepanel behavior
  browser.sidePanel?.setPanelBehavior?.({ openPanelOnActionClick: true }).catch((error) => {
    console.error('Failed to set sidepanel behavior:', error);
  });

  // Handle extension icon click - open/close sidepanel
  browser.action.onClicked.addListener(async (tab) => {
    console.log('Extension icon clicked for tab:', tab.id);
    
    try {
      // Check if sidepanel is supported
      if (browser.sidePanel) {
        // Open the sidepanel for the current tab
        await browser.sidePanel.open({
          tabId: tab.id
        });
        console.log('Sidepanel opened successfully');
      } else {
        console.warn('Sidepanel API not supported in this browser');
        
        // Fallback: Open extension in a new tab if sidepanel not supported
        await browser.tabs.create({
          url: browser.runtime.getURL('sidepanel/index.html')
        });
      }
    } catch (error) {
      console.error('Failed to open sidepanel:', error);
      
      // Fallback: Try opening in popup or new tab
      try {
        await browser.tabs.create({
          url: browser.runtime.getURL('sidepanel/index.html')
        });
      } catch (fallbackError) {
        console.error('Fallback also failed:', fallbackError);
      }
    }
  });

  // Handle analyze job requests from sidepanel
  onMessage("analyze-job", async (message) => {
    console.log('Analyzing job posting:', message.data);
    
    // Get the current active tab to analyze
    const [activeTab] = await browser.tabs.query({ active: true, currentWindow: true });
    
    if (!activeTab?.url) {
      sendMessage("status-update", { status: "No active tab found" }, "sidepanel");
      return { error: "No active tab to analyze" };
    }

    // Simulate job analysis based on current tab
    await new Promise(resolve => setTimeout(resolve, 2000));
    
    // Send status update to sidepanel
    sendMessage("status-update", { 
      status: `Analysis complete for ${new URL(activeTab.url).hostname}` 
    }, "sidepanel");
    
    return { 
      result: "Job requirements extracted successfully",
      url: activeTab.url,
      title: activeTab.title
    };
  });

  // Handle quick apply requests from sidepanel  
  onMessage("quick-apply", async (message) => {
    console.log('Quick apply requested:', message.data);
    
    // Get the current active tab
    const [activeTab] = await browser.tabs.query({ active: true, currentWindow: true });
    
    // Simulate application process
    await new Promise(resolve => setTimeout(resolve, 1500));
    
    // Send status update to sidepanel
    sendMessage("status-update", { 
      status: `Application submitted for ${activeTab?.title || 'current job'}` 
    }, "sidepanel");
    
    return { 
      success: true,
      jobTitle: activeTab?.title,
      url: activeTab?.url
    };
  });

  // Handle sidepanel ready event
  onMessage("sidepanel-ready", async () => {
    console.log('Sidepanel is ready');
    
    // Get current tab info and send to sidepanel
    const [activeTab] = await browser.tabs.query({ active: true, currentWindow: true });
    
    if (activeTab) {
      sendMessage("tab-info", {
        url: activeTab.url,
        title: activeTab.title,
        id: activeTab.id
      }, "sidepanel");
    }
    
    return { status: "Background ready" };
  });

  // Listen for tab updates to notify sidepanel
  browser.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
    if (changeInfo.status === 'complete' && tab.active) {
      // Notify sidepanel about the new tab
      sendMessage("tab-updated", {
        url: tab.url,
        title: tab.title,
        id: tab.id
      }, "sidepanel").catch(() => {
        // Sidepanel might not be open, ignore error
      });
    }
  });

  // Listen for active tab changes
  browser.tabs.onActivated.addListener(async (activeInfo) => {
    const tab = await browser.tabs.get(activeInfo.tabId);
    
    // Notify sidepanel about the active tab change
    sendMessage("tab-activated", {
      url: tab.url,
      title: tab.title,
      id: tab.id
    }, "sidepanel").catch(() => {
      // Sidepanel might not be open, ignore error
    });
  });

  console.log('Background script setup complete with sidepanel integration');
});
