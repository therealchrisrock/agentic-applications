import { useState, useEffect } from 'react';
import { Button, Input, Label, Card, CardContent, CardHeader, CardTitle } from '@agentic-applications/ui';
import { browser } from 'wxt/browser';

interface User {
  id: string;
  email: string;
  name?: string;
}

interface AuthState {
  isAuthenticated: boolean;
  user: User | null;
  token: string | null;
}

const BACKEND_URL = 'http://localhost:8000';

export function AuthManager({ onAuthChange }: { onAuthChange: (authState: AuthState) => void }) {
  const [authState, setAuthState] = useState<AuthState>({
    isAuthenticated: false,
    user: null,
    token: null,
  });
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string>('');

  // Form state
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');

  useEffect(() => {
    // Check for stored auth on mount
    loadStoredAuth();
  }, []);

  useEffect(() => {
    onAuthChange(authState);
  }, [authState, onAuthChange]);

  const loadStoredAuth = async () => {
    try {
      const result = await browser.storage.local.get(['authToken', 'user']);
      if (result.authToken && result.user) {
        // Validate token with backend
        const isValid = await validateToken(result.authToken);
        if (isValid) {
          setAuthState({
            isAuthenticated: true,
            user: result.user,
            token: result.authToken,
          });
          return; // Early return, setAuthState will trigger useEffect
        } else {
          // Clear invalid token
          await browser.storage.local.clear();
        }
      }
      
      // No stored auth or invalid token - explicitly set unauthenticated state
      setAuthState({
        isAuthenticated: false,
        user: null,
        token: null,
      });
    } catch (error) {
      console.error('Error loading stored auth:', error);
      // On error, also set unauthenticated state
      setAuthState({
        isAuthenticated: false,
        user: null,
        token: null,
      });
    }
  };

  const validateToken = async (token: string): Promise<boolean> => {
    try {
      const response = await fetch(`${BACKEND_URL}/api/v1/auth/validate`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ authorization: `Bearer ${token}` }),
      });

      if (response.ok) {
        const data = await response.json();
        return data.valid === true;
      }
      return false;
    } catch (error) {
      console.error('Error validating token:', error);
      return false;
    }
  };

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setError('');

    try {
      // For demonstration, we'll simulate creating a token
      // In a real app, this would go through your web app's signup/signin
      const mockUser = {
        id: 'ext-user-' + Date.now(),
        email,
        name: email.split('@')[0],
      };

      // Generate token from backend
      const tokenResponse = await fetch(`${BACKEND_URL}/api/v1/auth/token`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          user_id: mockUser.id,
          email: mockUser.email,
          name: mockUser.name,
        }),
      });

      if (!tokenResponse.ok) {
        throw new Error('Failed to generate authentication token');
      }

      const tokenData = await tokenResponse.json();

      // Store auth data
      await browser.storage.local.set({
        authToken: tokenData.access_token,
        user: mockUser,
      });

      setAuthState({
        isAuthenticated: true,
        user: mockUser,
        token: tokenData.access_token,
      });
    } catch (error) {
      setError(error instanceof Error ? error.message : 'Login failed');
    } finally {
      setIsLoading(false);
    }
  };

  const handleDiscordAuth = async () => {
    setIsLoading(true);
    setError('');

    try {
      // Open the web app's Discord OAuth flow in a new tab
      const authUrl = 'http://localhost:3001/api/auth/signin?provider=discord';
      const tab = await browser.tabs.create({ url: authUrl });

      // Listen for messages from the web app
      const messageListener = (message: any, sender: browser.runtime.MessageSender) => {
        if (sender.tab?.id === tab.id && message.type === 'DISCORD_AUTH_SUCCESS') {
          // Extract user info and generate token
          handleDiscordAuthSuccess(message.user);
          browser.tabs.remove(tab.id!);
          browser.runtime.onMessage.removeListener(messageListener);
        } else if (sender.tab?.id === tab.id && message.type === 'DISCORD_AUTH_ERROR') {
          setError('Discord authentication failed');
          browser.tabs.remove(tab.id!);
          browser.runtime.onMessage.removeListener(messageListener);
          setIsLoading(false);
        }
      };

      browser.runtime.onMessage.addListener(messageListener);

      // Set a timeout to clean up if no response
      setTimeout(() => {
        browser.runtime.onMessage.removeListener(messageListener);
        setIsLoading(false);
      }, 60000); // 1 minute timeout
    } catch (error) {
      setError('Failed to open Discord authentication');
      setIsLoading(false);
    }
  };

  const handleDiscordAuthSuccess = async (user: any) => {
    try {
      // Generate token from backend using Discord user info
      const tokenResponse = await fetch(`${BACKEND_URL}/api/v1/auth/token`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          user_id: user.id,
          email: user.email,
          name: user.name,
        }),
      });

      if (!tokenResponse.ok) {
        throw new Error('Failed to generate authentication token');
      }

      const tokenData = await tokenResponse.json();

      // Store auth data
      await browser.storage.local.set({
        authToken: tokenData.access_token,
        user: {
          id: user.id,
          email: user.email,
          name: user.name,
        },
      });

      setAuthState({
        isAuthenticated: true,
        user: {
          id: user.id,
          email: user.email,
          name: user.name,
        },
        token: tokenData.access_token,
      });
    } catch (error) {
      setError(error instanceof Error ? error.message : 'Token generation failed');
    } finally {
      setIsLoading(false);
    }
  };

  const handleLogout = async () => {
    await browser.storage.local.clear();
    setAuthState({
      isAuthenticated: false,
      user: null,
      token: null,
    });
    setEmail('');
    setPassword('');
  };

  if (authState.isAuthenticated && authState.user) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="text-sm">Authenticated</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          <div>
            <p className="text-xs text-muted-foreground">Signed in as:</p>
            <p className="text-sm font-medium">{authState.user.email}</p>
          </div>
          <Button
            size="sm"
            variant="outline"
            onClick={handleLogout}
            className="w-full"
          >
            Sign Out
          </Button>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="shadow-lg border-l-4 border-l-primary">
      <CardHeader className="text-center pb-4">
        <CardTitle className="text-lg font-semibold text-foreground">Welcome Back</CardTitle>
        <p className="text-sm text-muted-foreground mt-1">Sign in to continue with Agent CV</p>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleLogin} className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="email" className="text-sm font-medium">Email</Label>
            <Input
              id="email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              size="sm"
              placeholder="your.email@example.com"
              className="h-10"
              required
            />
          </div>
          <div className="space-y-2">
            <Label htmlFor="password" className="text-sm font-medium">Password</Label>
            <Input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              size="sm"
              placeholder="••••••••"
              className="h-10"
              required
            />
          </div>
          {error && (
            <div className="p-3 bg-destructive/10 border border-destructive/20 rounded-md">
              <p className="text-sm text-destructive">{error}</p>
            </div>
          )}
          <Button 
            type="submit" 
            size="sm" 
            className="w-full h-10 bg-primary hover:bg-primary/90 text-primary-foreground font-medium"
            disabled={isLoading}
          >
            {isLoading ? 'Signing in...' : 'Sign In'}
          </Button>
        </form>
        
        <div className="relative my-6">
          <div className="absolute inset-0 flex items-center">
            <span className="w-full border-t border-border" />
          </div>
          <div className="relative flex justify-center text-xs uppercase">
            <span className="bg-background px-3 text-muted-foreground font-medium">Or continue with</span>
          </div>
        </div>
        
        <Button
          variant="outline"
          size="sm"
          onClick={handleDiscordAuth}
          disabled={isLoading}
          className="w-full h-10 border-border hover:bg-muted/50"
        >
          <svg className="mr-2 h-4 w-4" viewBox="0 0 24 24" fill="currentColor">
            <path d="M20.317 4.37a19.791 19.791 0 0 0-4.885-1.515a.074.074 0 0 0-.079.037c-.21.375-.444.864-.608 1.25a18.27 18.27 0 0 0-5.487 0a12.64 12.64 0 0 0-.617-1.25a.077.077 0 0 0-.079-.037A19.736 19.736 0 0 0 3.677 4.37a.07.07 0 0 0-.032.027C.533 9.046-.32 13.58.099 18.057a.082.082 0 0 0 .031.057a19.9 19.9 0 0 0 5.993 3.03a.078.078 0 0 0 .084-.028a14.09 14.09 0 0 0 1.226-1.994a.076.076 0 0 0-.041-.106a13.107 13.107 0 0 1-1.872-.892a.077.077 0 0 1-.008-.128a10.2 10.2 0 0 0 .372-.292a.074.074 0 0 1 .077-.01c3.928 1.793 8.18 1.793 12.062 0a.074.074 0 0 1 .078.01c.12.098.246.198.373.292a.077.077 0 0 1-.006.127a12.299 12.299 0 0 1-1.873.892a.077.077 0 0 0-.041.107c.36.698.772 1.362 1.225 1.993a.076.076 0 0 0 .084.028a19.839 19.839 0 0 0 6.002-3.03a.077.077 0 0 0 .032-.054c.5-5.177-.838-9.674-3.549-13.66a.061.061 0 0 0-.031-.03zM8.02 15.33c-1.183 0-2.157-1.085-2.157-2.419c0-1.333.956-2.419 2.157-2.419c1.21 0 2.176 1.096 2.157 2.42c0 1.333-.956 2.418-2.157 2.418zm7.975 0c-1.183 0-2.157-1.085-2.157-2.419c0-1.333.955-2.419 2.157-2.419c1.21 0 2.176 1.096 2.157 2.42c0 1.333-.946 2.418-2.157 2.418z"/>
          </svg>
          Discord
        </Button>
      </CardContent>
    </Card>
  );
}