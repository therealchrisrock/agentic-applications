// Extension authentication bridge
// This script runs on the web app to communicate auth success to the browser extension

(function() {
  // Check if we're in an extension context by looking for NextAuth session data
  function checkAuthStatus() {
    // Wait for the page to load and check if user is authenticated
    const checkInterval = setInterval(() => {
      // Look for NextAuth session indicators
      const sessionCookie = document.cookie.includes('next-auth.session-token');
      const authState = sessionStorage.getItem('next-auth.state');
      
      // Also check for URL parameters that indicate successful Discord auth
      const urlParams = new URLSearchParams(window.location.search);
      const isCallback = window.location.pathname.includes('/api/auth/callback');
      
      if (sessionCookie || isCallback) {
        // Try to extract user data from the session
        fetch('/api/auth/session')
          .then(response => response.json())
          .then(session => {
            if (session && session.user) {
              // Send success message to extension
              chrome.runtime.sendMessage({
                type: 'DISCORD_AUTH_SUCCESS',
                user: {
                  id: session.user.id,
                  email: session.user.email,
                  name: session.user.name
                }
              });
              clearInterval(checkInterval);
            }
          })
          .catch(() => {
            // If we can't get session, send error
            chrome.runtime.sendMessage({
              type: 'DISCORD_AUTH_ERROR',
              error: 'Failed to retrieve session'
            });
            clearInterval(checkInterval);
          });
      }
    }, 1000);
    
    // Clear interval after 30 seconds to avoid infinite checking
    setTimeout(() => clearInterval(checkInterval), 30000);
  }
  
  // Only run if we detect this is likely an extension-opened tab
  if (document.referrer === '' && window.opener === null) {
    checkAuthStatus();
  }
})();