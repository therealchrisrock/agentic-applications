# WebExtension Persistent Hooks

This directory contains React hooks for managing persistent data in the webextension using Chrome's storage API.

## useRouter Hook

The `useRouter` hook provides persistent routing for the sidepanel with the following features:

- **Persistence**: Current view persists across browser restarts and extension reloads
- **Real-time Sync**: View changes sync across all extension instances
- **Type Safety**: Full TypeScript support with predefined view types
- **Loading States**: Built-in loading state management

### Usage

```tsx
import { useRouter } from './hooks/useRouter';

function App() {
  const { currentView, navigate, navigateTo, isLoading } = useRouter();

  if (isLoading) {
    return <div>Loading...</div>;
  }

  return (
    <div>
      <button onClick={() => navigate('dashboard')}>Dashboard</button>
      <button onClick={() => navigateTo('job-analysis')}>Analysis</button>
      {/* Render current view based on currentView */}
    </div>
  );
}
```

### API

- `currentView`: Current view state (View type)
- `navigate(viewString: string)`: Navigate using string (with validation)
- `navigateTo(view: View)`: Navigate using typed View enum
- `isLoading`: Boolean indicating if storage is loading

## useStorage Hook

The `useStorage` hook provides a generic interface for persisting any data type:

### Usage

```tsx
import { useStorage } from './hooks/useStorage';

function UserPreferences() {
  const [preferences, setPreferences, isLoading] = useStorage(
    'user:preferences',
    { theme: 'light', autoApply: false },
    'local' // or 'sync' for cross-device sync
  );

  if (isLoading) return <div>Loading preferences...</div>;

  return (
    <div>
      <select 
        value={preferences.theme}
        onChange={(e) => setPreferences({
          ...preferences,
          theme: e.target.value
        })}
      >
        <option value="light">Light</option>
        <option value="dark">Dark</option>
      </select>
    </div>
  );
}
```

### API

- `useStorage<T>(key: string, defaultValue: T, area?: 'local' | 'sync')`
- Returns `[value, setValue, isLoading]`
- Automatically syncs changes across extension instances
- Full TypeScript support for custom data types

## Storage Areas

- **local**: Data stays on the current device
- **sync**: Data syncs across devices (limited to 100KB)

## Examples

### User Settings
```tsx
const [settings, setSettings] = useStorage('app:settings', {
  notifications: true,
  autoAnalyze: false,
  maxApplications: 10
});
```

### Job Application History
```tsx
interface JobApplication {
  id: string;
  company: string;
  position: string;
  appliedAt: Date;
  status: 'pending' | 'rejected' | 'interview' | 'offer';
}

const [applications, setApplications] = useStorage<JobApplication[]>(
  'job:applications',
  []
);
```

### Resume Cache
```tsx
interface ResumeData {
  id: string;
  name: string;
  content: string;
  lastOptimized: Date;
  atsScore: number;
}

const [resumes, setResumes] = useStorage<ResumeData[]>(
  'resumes:cache',
  []
);
```

## Best Practices

1. **Use descriptive keys**: Prefix with feature/module name
2. **Keep sync storage small**: Use local storage for large data
3. **Provide sensible defaults**: Always include fallback values  
4. **Handle loading states**: Show UI feedback while data loads
5. **Type your data**: Use TypeScript interfaces for complex data

## Implementation Notes

- Uses Chrome's `storage.local` and `storage.sync` APIs
- Automatically handles storage change events for real-time sync
- Includes error handling and fallback to local state
- Requires `storage` permission in manifest.json
