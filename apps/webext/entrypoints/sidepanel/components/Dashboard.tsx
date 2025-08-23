import { Button, Card, CardContent, CardHeader, CardTitle, Badge, Progress } from "@agentic-applications/ui";
import { useState, useEffect, useRef } from "react";
import { browser } from "wxt/browser";

interface User {
  id: string;
  email: string;
  name?: string;
}

interface DashboardProps {
  onNavigate: (view: string) => void;
  user: User | null;
}

export function Dashboard({ onNavigate, user }: DashboardProps) {
  const [showUserMenu, setShowUserMenu] = useState(false);
  const menuRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (menuRef.current && !menuRef.current.contains(event.target as Node)) {
        setShowUserMenu(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleLogout = async () => {
    await browser.storage.local.clear();
    window.location.reload();
  };

  return (
    <div className="w-80 h-screen bg-background flex flex-col">
      {/* Extension Header */}
      <div className="p-4 border-b border-border bg-card/50 backdrop-blur-sm">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-8 h-8 bg-primary rounded-lg flex items-center justify-center shadow-sm">
              <span className="text-primary-foreground font-bold text-sm">AI</span>
            </div>
            <span className="text-base font-bold text-foreground">Agent CV</span>
          </div>
          <div className="relative" ref={menuRef}>
            <button
              onClick={() => setShowUserMenu(!showUserMenu)}
              className="w-8 h-8 bg-muted/50 rounded-full flex items-center justify-center border border-border hover:bg-muted/70 transition-colors"
            >
              <span className="text-muted-foreground text-xs font-medium">
                {user?.name ? user.name.charAt(0).toUpperCase() : user?.email?.charAt(0).toUpperCase() || 'U'}
              </span>
            </button>
            
            {showUserMenu && (
              <div className="absolute right-0 top-10 w-48 bg-card border border-border rounded-md shadow-lg z-50">
                <div className="p-3 border-b border-border">
                  <p className="text-xs text-muted-foreground">Signed in as</p>
                  <p className="text-sm font-medium text-foreground truncate">{user?.email}</p>
                </div>
                <div className="p-2">
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={handleLogout}
                    className="w-full justify-start text-left h-8 px-2 text-sm"
                  >
                    Sign Out
                  </Button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Dashboard Content */}
      <div className="flex-1 p-4 space-y-6 overflow-y-auto">
        {/* Quick Stats */}
        <Card className="shadow-sm border-l-4 border-l-primary">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-semibold text-foreground flex items-center space-x-2">
              <div className="w-4 h-4 bg-primary/10 rounded flex items-center justify-center">
                <div className="w-2 h-2 bg-primary rounded-full"></div>
              </div>
              <span>This Week</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="grid grid-cols-1 gap-2">
              <div className="flex justify-between items-center py-1">
                <span className="text-sm text-muted-foreground">Jobs Analyzed</span>
                <Badge variant="secondary" className="bg-accent/10 text-accent font-medium">
                  12
                </Badge>
              </div>
              <div className="flex justify-between items-center py-1">
                <span className="text-sm text-muted-foreground">Applications</span>
                <Badge variant="secondary" className="bg-primary/10 text-primary font-medium">
                  5
                </Badge>
              </div>
              <div className="flex justify-between items-center py-1">
                <span className="text-sm text-muted-foreground">Match Score Avg</span>
                <Badge variant="secondary" className="bg-secondary/10 text-secondary font-medium">
                  87%
                </Badge>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Current Resume */}
        <Card className="shadow-sm">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-semibold text-foreground">Active Resume</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-foreground font-medium">Software Engineer CV</span>
              <Badge className="bg-primary text-primary-foreground">Updated</Badge>
            </div>
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-muted-foreground">ATS Score</span>
                <span className="text-foreground font-medium">92%</span>
              </div>
              <Progress value={92} className="h-2 bg-muted" />
            </div>
            <Button 
              size="sm" 
              variant="outline" 
              className="w-full border-primary text-primary hover:bg-primary hover:text-primary-foreground"
              onClick={() => onNavigate('resume-match')}
            >
              Optimize for Job
            </Button>
          </CardContent>
        </Card>

        {/* Recent Activity */}
        <Card className="shadow-sm">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-semibold text-foreground">Recent Activity</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="flex items-center space-x-3">
              <div className="w-2 h-2 bg-accent rounded-full"></div>
              <span className="text-sm text-foreground">Analyzed Google SWE role</span>
            </div>
            <div className="flex items-center space-x-3">
              <div className="w-2 h-2 bg-primary rounded-full"></div>
              <span className="text-sm text-foreground">Applied to Meta position</span>
            </div>
            <div className="flex items-center space-x-3">
              <div className="w-2 h-2 bg-muted-foreground rounded-full"></div>
              <span className="text-sm text-muted-foreground">Updated CV keywords</span>
            </div>
          </CardContent>
        </Card>

        {/* Quick Actions */}
        <div className="space-y-3">
          <Button 
            size="sm"
            className="w-full bg-primary hover:bg-primary/90 text-primary-foreground shadow-sm"
            onClick={() => onNavigate('job-analysis')}
          >
            Analyze Current Job
          </Button>
          <Button 
            variant="outline" 
            size="sm"
            className="w-full border-border hover:bg-muted/50"
            onClick={() => onNavigate('quick-apply')}
          >
            Quick Apply
          </Button>
        </div>
      </div>
    </div>
  );
}