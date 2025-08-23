import { useEffect, useState } from 'react';
import { storage } from '@wxt-dev/storage';

export type View = 'dashboard' | 'job-analysis' | 'quick-apply' | 'resume-match';

const CURRENT_VIEW_KEY = 'sidepanel:currentView';
const DEFAULT_VIEW: View = 'dashboard';

export function useRouter() {
  const [currentView, setCurrentView] = useState<View>(DEFAULT_VIEW);
  const [isLoading, setIsLoading] = useState(true);

  // Load the stored view on mount
  useEffect(() => {
    const loadStoredView = async () => {
      try {
        const storedView = await storage.getItem<View>(`local:${CURRENT_VIEW_KEY}`);
        if (storedView && ['dashboard', 'job-analysis', 'quick-apply', 'resume-match'].includes(storedView)) {
          setCurrentView(storedView);
        }
      } catch (error) {
        console.error('Failed to load stored view:', error);
        setCurrentView(DEFAULT_VIEW);
      } finally {
        setIsLoading(false);
      }
    };

    loadStoredView();

    // Listen for storage changes to sync across different instances
    const unwatch = storage.watch<View>(`local:${CURRENT_VIEW_KEY}`, (newView: View | null) => {
      if (newView && ['dashboard', 'job-analysis', 'quick-apply', 'resume-match'].includes(newView)) {
        setCurrentView(newView);
      }
    });

    return unwatch;
  }, []);

  // Navigate to a new view and persist it
  const navigateTo = async (view: View) => {
    try {
      setCurrentView(view);
      await storage.setItem(`local:${CURRENT_VIEW_KEY}`, view);
    } catch (error) {
      console.error('Failed to persist view:', error);
      // Still update the local state even if storage fails
      setCurrentView(view);
    }
  };

  // Navigate with string parameter for compatibility
  const navigate = (viewString: string) => {
    const view = viewString as View;
    if (['dashboard', 'job-analysis', 'quick-apply', 'resume-match'].includes(view)) {
      navigateTo(view);
    } else {
      console.warn(`Invalid view: ${viewString}, defaulting to dashboard`);
      navigateTo(DEFAULT_VIEW);
    }
  };

  return {
    currentView,
    navigate,
    navigateTo,
    isLoading
  };
}