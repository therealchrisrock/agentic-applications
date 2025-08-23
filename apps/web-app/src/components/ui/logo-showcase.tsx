"use client"

import { Logo } from "./logo"

export function LogoShowcase() {
  return (
    <div className="space-y-8 p-6">
      <h2 className="text-2xl font-bold mb-6">Agent CV Logo Usage Examples</h2>
      
      {/* Navigation/Header Usage */}
      <section className="space-y-4">
        <h3 className="text-lg font-semibold text-muted-foreground">Navigation & Headers</h3>
        <div className="bg-card border rounded-lg p-4 flex items-center justify-between">
          <Logo size="sm" />
          <nav className="flex gap-4 text-sm">
            <span>Dashboard</span>
            <span>Templates</span>
            <span>Profile</span>
          </nav>
        </div>
      </section>

      {/* Size Variations */}
      <section className="space-y-4">
        <h3 className="text-lg font-semibold text-muted-foreground">Size Variations</h3>
        <div className="bg-card border rounded-lg p-6 flex items-end gap-8">
          <div className="text-center space-y-2">
            <Logo size="xs" />
            <p className="text-xs text-muted-foreground">xs (24px)</p>
          </div>
          <div className="text-center space-y-2">
            <Logo size="sm" />
            <p className="text-xs text-muted-foreground">sm (32px)</p>
          </div>
          <div className="text-center space-y-2">
            <Logo size="md" />
            <p className="text-xs text-muted-foreground">md (48px)</p>
          </div>
          <div className="text-center space-y-2">
            <Logo size="lg" />
            <p className="text-xs text-muted-foreground">lg (64px)</p>
          </div>
          <div className="text-center space-y-2">
            <Logo size="xl" />
            <p className="text-xs text-muted-foreground">xl (96px)</p>
          </div>
        </div>
      </section>

      {/* Variant Examples */}
      <section className="space-y-4">
        <h3 className="text-lg font-semibold text-muted-foreground">Logo Variants</h3>
        <div className="grid grid-cols-3 gap-4">
          <div className="bg-card border rounded-lg p-4 text-center space-y-3">
            <Logo variant="full" size="md" />
            <p className="text-sm text-muted-foreground">Full Logo</p>
          </div>
          <div className="bg-card border rounded-lg p-4 text-center space-y-3">
            <Logo variant="icon-only" size="md" />
            <p className="text-sm text-muted-foreground">Icon Only</p>
          </div>
          <div className="bg-card border rounded-lg p-4 text-center space-y-3">
            <Logo variant="text-only" size="md" />
            <p className="text-sm text-muted-foreground">Text Only</p>
          </div>
        </div>
      </section>

      {/* Authentication Pages */}
      <section className="space-y-4">
        <h3 className="text-lg font-semibold text-muted-foreground">Authentication Page</h3>
        <div className="bg-card border rounded-lg p-8 text-center space-y-4">
          <Logo size="xl" />
          <h1 className="text-2xl font-bold">Welcome to Agent CV</h1>
          <p className="text-muted-foreground">Sign in to continue</p>
        </div>
      </section>

      {/* Loading State */}
      <section className="space-y-4">
        <h3 className="text-lg font-semibold text-muted-foreground">Loading State</h3>
        <div className="bg-card border rounded-lg p-8 text-center space-y-4">
          <div className="animate-pulse">
            <Logo size="lg" />
          </div>
          <p className="text-muted-foreground">Loading your resume...</p>
        </div>
      </section>

      {/* Empty State */}
      <section className="space-y-4">
        <h3 className="text-lg font-semibold text-muted-foreground">Empty State</h3>
        <div className="bg-card border rounded-lg p-8 text-center space-y-4">
          <div className="opacity-50">
            <Logo size="md" />
          </div>
          <div>
            <h3 className="font-semibold">No resumes yet</h3>
            <p className="text-sm text-muted-foreground">Create your first AI-powered resume</p>
          </div>
        </div>
      </section>
    </div>
  )
}