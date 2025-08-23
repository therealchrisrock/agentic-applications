"use client"

import type React from "react"

import { useState } from "react"
import { 
  Card, 
  CardContent,
  Button,
  Input,
  Textarea,
  Badge,
  Avatar,
  AvatarFallback,
  AvatarImage,
  ScrollArea,
  Sheet,
  SheetContent,
  SheetHeader,
  SheetTitle,
  SheetTrigger 
} from "@agentic-applications/ui";
import Link from "next/link";
import { Settings, Sparkles, Plus } from "lucide-react";

export default function ResumeBuilderPage() {
  const [isDrawerOpen, setIsDrawerOpen] = useState(false)
  const [showCommandMenu, setShowCommandMenu] = useState(false)
  const [commandPosition, setCommandPosition] = useState({ x: 0, y: 0 })

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "/" && e.target instanceof HTMLElement) {
      e.preventDefault()
      const rect = e.target.getBoundingClientRect()
      setCommandPosition({ x: rect.left, y: rect.bottom })
      setShowCommandMenu(true)
    }
  }

  const addBlock = (blockType: string) => {
    setShowCommandMenu(false)
    // Block addition logic would go here
    console.log(`[v0] Adding ${blockType} block`)
  }

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b border-border bg-card sticky top-0 z-40">
        <div className="container mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <Link href="/dashboard" className="flex items-center space-x-2">
              <div className="w-8 h-8 bg-primary rounded-lg flex items-center justify-center">
                <span className="text-primary-foreground font-bold text-sm">AI</span>
              </div>
              <span className="text-xl font-bold text-foreground">ResumeGen</span>
            </Link>
            <span className="text-muted-foreground">/</span>
            <span className="text-foreground">Resume Builder</span>
          </div>
          <div className="flex items-center space-x-3">
            <Sheet open={isDrawerOpen} onOpenChange={setIsDrawerOpen}>
              <SheetTrigger asChild>
                <Button variant="outline" size="sm" className="border-border text-foreground bg-transparent">
                  <Settings className="w-4 h-4 mr-2" />
                  Settings
                </Button>
              </SheetTrigger>
              <SheetContent side="right" className="w-80 bg-card border-border">
                <SheetHeader>
                  <SheetTitle className="text-foreground">Resume Settings</SheetTitle>
                </SheetHeader>
                <ScrollArea className="h-full mt-6">
                  <div className="space-y-6">
                    {/* AI Assistant */}
                    <Card className="bg-accent/5 border-accent/20">
                      <CardContent className="p-4 space-y-3">
                        <div className="flex items-center gap-2 mb-3">
                          <Sparkles className="w-4 h-4 text-primary" />
                          <span className="text-sm font-medium text-foreground">AI Assistant</span>
                        </div>
                        <div className="p-3 bg-background rounded-lg border border-border">
                          <p className="text-xs text-muted-foreground mb-2">Suggestion:</p>
                          <p className="text-sm text-foreground">
                            Add quantified achievements to your experience section. For example: "Increased user
                            engagement by 40%"
                          </p>
                          <Button size="sm" className="mt-2 bg-primary hover:bg-primary/90 text-primary-foreground">
                            Apply
                          </Button>
                        </div>
                        <Button
                          variant="outline"
                          size="sm"
                          className="w-full border-border text-foreground bg-transparent"
                        >
                          Get More Suggestions
                        </Button>
                      </CardContent>
                    </Card>

                    {/* Template Settings */}
                    <Card className="bg-card border-border">
                      <CardContent className="p-4 space-y-4">
                        <h3 className="text-sm font-medium text-foreground">Template Settings</h3>
                        <div>
                          <label className="text-xs text-muted-foreground">Color Scheme</label>
                          <div className="flex gap-2 mt-1">
                            <div className="w-6 h-6 bg-primary rounded border-2 border-primary cursor-pointer"></div>
                            <div className="w-6 h-6 bg-blue-500 rounded border border-border cursor-pointer"></div>
                            <div className="w-6 h-6 bg-purple-500 rounded border border-border cursor-pointer"></div>
                            <div className="w-6 h-6 bg-red-500 rounded border border-border cursor-pointer"></div>
                          </div>
                        </div>
                        <div>
                          <label className="text-xs text-muted-foreground">Font Style</label>
                          <div className="mt-1 space-y-1">
                            <Button
                              variant="outline"
                              size="sm"
                              className="w-full justify-start text-xs border-primary bg-primary/5 text-primary"
                            >
                              Professional
                            </Button>
                            <Button
                              variant="outline"
                              size="sm"
                              className="w-full justify-start text-xs border-border text-foreground bg-transparent"
                            >
                              Modern
                            </Button>
                            <Button
                              variant="outline"
                              size="sm"
                              className="w-full justify-start text-xs border-border text-foreground bg-transparent"
                            >
                              Classic
                            </Button>
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  </div>
                </ScrollArea>
              </SheetContent>
            </Sheet>
            <Button variant="outline" size="sm" className="border-border text-foreground bg-transparent">
              Save Draft
            </Button>
            <Button size="sm" className="bg-primary hover:bg-primary/90 text-primary-foreground">
              Export PDF
            </Button>
            <Avatar className="w-8 h-8">
              <AvatarImage src="/professional-headshot.png" />
              <AvatarFallback className="bg-primary text-primary-foreground">JD</AvatarFallback>
            </Avatar>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-4 py-8 max-w-4xl">
        <div
          className="bg-white border border-border rounded-lg shadow-lg p-8 min-h-[800px] relative"
          onKeyDown={handleKeyDown}
        >
          {/* Editable Resume Content */}
          <div className="space-y-6">
            {/* Personal Info - Editable */}
            <div className="text-center border-b border-gray-200 pb-6 group hover:bg-gray-50/50 rounded-lg p-4 -m-4 transition-colors">
              <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity">
                <Button size="sm" variant="ghost" className="h-6 w-6 p-0 text-gray-400 hover:text-primary">
                  <Settings className="w-3 h-3" />
                </Button>
              </div>
              <Input
                className="text-3xl font-bold text-gray-900 text-center border-none bg-transparent p-0 focus:ring-0 focus:border-none"
                defaultValue="John Doe"
                style={{ fontSize: "1.875rem", lineHeight: "2.25rem" }}
              />
              <Input
                className="text-xl text-gray-600 text-center border-none bg-transparent p-0 mt-2 focus:ring-0 focus:border-none"
                defaultValue="Senior Software Engineer"
                style={{ fontSize: "1.25rem", lineHeight: "1.75rem" }}
              />
              <div className="flex justify-center items-center gap-2 mt-2">
                <Input
                  className="text-sm text-gray-500 text-center border-none bg-transparent p-0 focus:ring-0 focus:border-none w-auto"
                  defaultValue="john.doe@example.com"
                />
                <span className="text-gray-400">•</span>
                <Input
                  className="text-sm text-gray-500 text-center border-none bg-transparent p-0 focus:ring-0 focus:border-none w-auto"
                  defaultValue="+1 (555) 123-4567"
                />
              </div>
            </div>

            {/* Professional Summary - Editable */}
            <div className="group hover:bg-gray-50/50 rounded-lg p-4 -m-4 transition-colors relative">
              <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity flex gap-1">
                <Button size="sm" variant="ghost" className="h-6 w-6 p-0 text-primary">
                  <Sparkles className="w-3 h-3" />
                </Button>
                <Button size="sm" variant="ghost" className="h-6 w-6 p-0 text-gray-400 hover:text-primary">
                  <Settings className="w-3 h-3" />
                </Button>
              </div>
              <h2 className="text-lg font-semibold text-gray-900 border-b border-gray-200 pb-1 mb-3">
                Professional Summary
              </h2>
              <Textarea
                className="text-sm text-gray-700 leading-relaxed border-none bg-transparent p-0 resize-none focus:ring-0 focus:border-none"
                defaultValue="Experienced software engineer with 5+ years developing scalable web applications. Passionate about creating user-friendly interfaces and optimizing performance. Seeking opportunities to lead technical projects and mentor junior developers."
                rows={3}
              />
            </div>

            {/* Work Experience - Editable */}
            <div className="group hover:bg-gray-50/50 rounded-lg p-4 -m-4 transition-colors relative">
              <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity flex gap-1">
                <Button size="sm" variant="ghost" className="h-6 w-6 p-0 text-primary">
                  <Plus className="w-3 h-3" />
                </Button>
                <Button size="sm" variant="ghost" className="h-6 w-6 p-0 text-gray-400 hover:text-primary">
                  <Settings className="w-3 h-3" />
                </Button>
              </div>
              <h2 className="text-lg font-semibold text-gray-900 border-b border-gray-200 pb-1 mb-3">
                Work Experience
              </h2>
              <div className="space-y-4">
                <div className="group/item hover:bg-white rounded p-2 -m-2 transition-colors">
                  <div className="flex justify-between items-start mb-1">
                    <div className="flex-1">
                      <Input
                        className="font-medium text-gray-900 border-none bg-transparent p-0 focus:ring-0 focus:border-none"
                        defaultValue="Senior Software Engineer"
                      />
                      <Input
                        className="text-sm text-gray-600 border-none bg-transparent p-0 focus:ring-0 focus:border-none mt-1"
                        defaultValue="TechCorp Inc."
                      />
                    </div>
                    <div className="flex gap-1">
                      <Input
                        className="text-sm text-gray-500 text-right border-none bg-transparent p-0 focus:ring-0 focus:border-none w-20"
                        defaultValue="Jan 2020"
                      />
                      <span className="text-sm text-gray-500">-</span>
                      <Input
                        className="text-sm text-gray-500 text-right border-none bg-transparent p-0 focus:ring-0 focus:border-none w-16"
                        defaultValue="Present"
                      />
                    </div>
                  </div>
                  <Textarea
                    className="text-sm text-gray-700 mt-2 border-none bg-transparent p-0 resize-none focus:ring-0 focus:border-none"
                    defaultValue="• Led development of microservices architecture serving 1M+ users&#10;• Improved application performance by 40% through code optimization&#10;• Mentored 3 junior developers and conducted technical interviews"
                    rows={3}
                  />
                </div>
              </div>
            </div>

            {/* Skills - Editable */}
            <div className="group hover:bg-gray-50/50 rounded-lg p-4 -m-4 transition-colors relative">
              <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity flex gap-1">
                <Button size="sm" variant="ghost" className="h-6 w-6 p-0 text-primary">
                  <Sparkles className="w-3 h-3" />
                </Button>
                <Button size="sm" variant="ghost" className="h-6 w-6 p-0 text-gray-400 hover:text-primary">
                  <Settings className="w-3 h-3" />
                </Button>
              </div>
              <h2 className="text-lg font-semibold text-gray-900 border-b border-gray-200 pb-1 mb-3">Skills</h2>
              <div className="space-y-3">
                <div>
                  <p className="text-sm font-medium text-gray-900 mb-2">Technical:</p>
                  <div className="flex flex-wrap gap-2">
                    <Badge className="bg-primary/10 text-primary border-primary/20 cursor-pointer hover:bg-primary/20">
                      React
                    </Badge>
                    <Badge className="bg-primary/10 text-primary border-primary/20 cursor-pointer hover:bg-primary/20">
                      TypeScript
                    </Badge>
                    <Badge className="bg-primary/10 text-primary border-primary/20 cursor-pointer hover:bg-primary/20">
                      Node.js
                    </Badge>
                    <Badge className="bg-primary/10 text-primary border-primary/20 cursor-pointer hover:bg-primary/20">
                      Python
                    </Badge>
                    <Badge className="bg-primary/10 text-primary border-primary/20 cursor-pointer hover:bg-primary/20">
                      AWS
                    </Badge>
                    <Button
                      size="sm"
                      variant="outline"
                      className="h-6 border-dashed border-gray-300 text-gray-400 bg-transparent hover:border-primary hover:text-primary"
                    >
                      + Add
                    </Button>
                  </div>
                </div>
                <div>
                  <p className="text-sm font-medium text-gray-900 mb-2">Soft Skills:</p>
                  <div className="flex flex-wrap gap-2">
                    <Badge className="bg-accent/10 text-accent-foreground border-accent/20 cursor-pointer hover:bg-accent/20">
                      Leadership
                    </Badge>
                    <Badge className="bg-accent/10 text-accent-foreground border-accent/20 cursor-pointer hover:bg-accent/20">
                      Communication
                    </Badge>
                    <Badge className="bg-accent/10 text-accent-foreground border-accent/20 cursor-pointer hover:bg-accent/20">
                      Problem Solving
                    </Badge>
                    <Button
                      size="sm"
                      variant="outline"
                      className="h-6 border-dashed border-gray-300 text-gray-400 bg-transparent hover:border-primary hover:text-primary"
                    >
                      + Add
                    </Button>
                  </div>
                </div>
              </div>
            </div>

            <div className="group hover:bg-gray-50/50 rounded-lg p-4 -m-4 transition-colors">
              <div className="border-2 border-dashed border-gray-200 rounded-lg p-6 text-center hover:border-primary transition-colors cursor-pointer">
                <p className="text-sm text-gray-400 mb-2">
                  Type <kbd className="px-2 py-1 bg-gray-100 rounded text-xs">/</kbd> to add a new section
                </p>
                <p className="text-xs text-gray-300">Education • Projects • Certifications • Languages</p>
              </div>
            </div>
          </div>

          {showCommandMenu && (
            <div
              className="absolute bg-white border border-border rounded-lg shadow-lg p-2 z-50 w-64"
              style={{ left: commandPosition.x, top: commandPosition.y }}
            >
              <div className="space-y-1">
                <Button
                  variant="ghost"
                  size="sm"
                  className="w-full justify-start text-sm"
                  onClick={() => addBlock("education")}
                >
                  <span className="mr-2">🎓</span>
                  Education
                </Button>
                <Button
                  variant="ghost"
                  size="sm"
                  className="w-full justify-start text-sm"
                  onClick={() => addBlock("projects")}
                >
                  <span className="mr-2">📋</span>
                  Projects
                </Button>
                <Button
                  variant="ghost"
                  size="sm"
                  className="w-full justify-start text-sm"
                  onClick={() => addBlock("certifications")}
                >
                  <span className="mr-2">🏆</span>
                  Certifications
                </Button>
                <Button
                  variant="ghost"
                  size="sm"
                  className="w-full justify-start text-sm"
                  onClick={() => addBlock("languages")}
                >
                  <span className="mr-2">🌐</span>
                  Languages
                </Button>
              </div>
            </div>
          )}
        </div>

        <div className="mt-4 text-center">
          <p className="text-xs text-muted-foreground">
            Click anywhere to edit • Type <kbd className="px-1 py-0.5 bg-muted rounded text-xs">/</kbd> to add sections
            •
            <Button variant="link" className="p-0 h-auto text-xs text-primary" onClick={() => setIsDrawerOpen(true)}>
              Open settings
            </Button>{" "}
            for AI suggestions
          </p>
        </div>
      </div>
    </div>
  );
}