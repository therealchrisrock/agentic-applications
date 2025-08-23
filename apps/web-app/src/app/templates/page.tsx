"use client";

import { useState, useMemo } from "react";
import { 
  Card, 
  CardContent, 
  CardDescription, 
  CardHeader, 
  CardTitle,
  Button,
  Badge,
  Input,
  Avatar,
  AvatarFallback,
  AvatarImage 
} from "@agentic-applications/ui";
import Link from "next/link";
import { api } from "~/trpc/react";
import { Loader2 } from "lucide-react";

const CATEGORIES = [
  { key: "all", label: "All", value: undefined },
  { key: "tech", label: "Tech", value: "tech" as const },
  { key: "creative", label: "Creative", value: "creative" as const },
  { key: "business", label: "Business", value: "business" as const },
  { key: "academic", label: "Academic", value: "academic" as const },
];

export default function TemplatesPage() {
  const [selectedCategory, setSelectedCategory] = useState<string>("all");
  const [searchQuery, setSearchQuery] = useState<string>("");

  // Get templates with filtering
  const { data: templates, isLoading, error } = api.template.getAll.useQuery({
    category: CATEGORIES.find(c => c.key === selectedCategory)?.value,
    search: searchQuery || undefined,
    limit: 50,
  });

  // Get categories with counts for the filter buttons
  const { data: categoryCounts } = api.template.getCategories.useQuery();

  // Filter templates based on search query locally for better UX
  const filteredTemplates = useMemo(() => {
    if (!templates) return [];
    if (!searchQuery) return templates;
    
    return templates.filter(template => 
      template.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      template.description.toLowerCase().includes(searchQuery.toLowerCase())
    );
  }, [templates, searchQuery]);

  const handleCategoryChange = (categoryKey: string) => {
    setSelectedCategory(categoryKey);
  };

  const handleSearch = (query: string) => {
    setSearchQuery(query);
  };

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b border-border bg-card">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <Link href="/dashboard" className="flex items-center space-x-2">
              <div className="w-8 h-8 bg-primary rounded-lg flex items-center justify-center">
                <span className="text-primary-foreground font-bold text-sm">AI</span>
              </div>
              <span className="text-xl font-bold text-foreground">ResumeGen</span>
            </Link>
            <span className="text-muted-foreground">/</span>
            <span className="text-foreground">Templates</span>
          </div>
          <div className="flex items-center space-x-4">
            <Link href="/dashboard">
              <Button variant="ghost" size="sm" className="text-foreground">
                Dashboard
              </Button>
            </Link>
            <Link href="/profile">
              <Button variant="ghost" size="sm" className="text-foreground">
                Profile
              </Button>
            </Link>
            <Avatar className="w-8 h-8">
              <AvatarImage src="/professional-headshot.png" />
              <AvatarFallback className="bg-primary text-primary-foreground">JD</AvatarFallback>
            </Avatar>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-4 py-8">
        {/* Hero Section */}
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-foreground mb-4">Choose Your Perfect Template</h1>
          <p className="text-xl text-muted-foreground max-w-2xl mx-auto mb-8">
            Professional, ATS-friendly resume templates designed to help you stand out in your job search
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center max-w-md mx-auto">
            <Input 
              placeholder="Search templates..." 
              className="bg-input border-border flex-1"
              value={searchQuery}
              onChange={(e) => handleSearch(e.target.value)}
            />
            <Button 
              className="bg-primary hover:bg-primary/90 text-primary-foreground"
              onClick={() => handleSearch(searchQuery)}
            >
              Search
            </Button>
          </div>
        </div>

        {/* Filter Categories */}
        <div className="flex flex-wrap gap-2 justify-center mb-8">
          {CATEGORIES.map((category) => {
            const count = categoryCounts?.find(c => c.name === category.value)?.count ?? 0;
            const isSelected = selectedCategory === category.key;
            
            return (
              <Button
                key={category.key}
                variant={isSelected ? "default" : "outline"}
                size="sm"
                onClick={() => handleCategoryChange(category.key)}
                className={
                  isSelected
                    ? "bg-primary hover:bg-primary/90 text-primary-foreground"
                    : "border-border text-foreground bg-transparent hover:bg-accent/10"
                }
              >
                {category.label}
                {category.value && count > 0 && (
                  <span className="ml-1 text-xs opacity-60">({count})</span>
                )}
              </Button>
            );
          })}
        </div>

        {/* Loading State */}
        {isLoading && (
          <div className="flex items-center justify-center py-12">
            <Loader2 className="h-8 w-8 animate-spin text-primary" />
            <span className="ml-2 text-muted-foreground">Loading templates...</span>
          </div>
        )}

        {/* Error State */}
        {error && (
          <div className="text-center py-12">
            <p className="text-red-500 mb-4">Failed to load templates</p>
            <Button 
              variant="outline" 
              onClick={() => window.location.reload()}
            >
              Try Again
            </Button>
          </div>
        )}

        {/* Templates Grid */}
        {filteredTemplates && filteredTemplates.length > 0 && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8 mb-12">
            {filteredTemplates.map((template) => (
              <TemplateCard key={template.id} template={template} />
            ))}
          </div>
        )}

        {/* Empty State */}
        {filteredTemplates && filteredTemplates.length === 0 && !isLoading && (
          <div className="text-center py-12">
            <p className="text-muted-foreground mb-4">
              {searchQuery ? `No templates found for "${searchQuery}"` : "No templates found"}
            </p>
            <Button 
              variant="outline"
              onClick={() => {
                setSearchQuery("");
                setSelectedCategory("all");
              }}
            >
              Clear Filters
            </Button>
          </div>
        )}

        {/* Features Section */}
        <div className="bg-card border border-border rounded-lg p-8 mb-12">
          <div className="text-center mb-8">
            <h2 className="text-2xl font-bold text-foreground mb-4">Why Our Templates Work</h2>
            <p className="text-muted-foreground max-w-2xl mx-auto">
              Every template is carefully crafted to help you get past ATS systems and impress hiring managers
            </p>
          </div>
          <div className="grid md:grid-cols-3 gap-8">
            <div className="text-center">
              <div className="w-12 h-12 bg-primary/10 rounded-lg flex items-center justify-center mx-auto mb-4">
                <span className="text-primary text-xl">✓</span>
              </div>
              <h3 className="font-semibold text-foreground mb-2">ATS-Optimized</h3>
              <p className="text-sm text-muted-foreground">
                All templates are tested to pass through Applicant Tracking Systems successfully
              </p>
            </div>
            <div className="text-center">
              <div className="w-12 h-12 bg-accent/10 rounded-lg flex items-center justify-center mx-auto mb-4">
                <span className="text-accent text-xl">🎨</span>
              </div>
              <h3 className="font-semibold text-foreground mb-2">Professional Design</h3>
              <p className="text-sm text-muted-foreground">
                Created by professional designers to make the best first impression
              </p>
            </div>
            <div className="text-center">
              <div className="w-12 h-12 bg-primary/10 rounded-lg flex items-center justify-center mx-auto mb-4">
                <span className="text-primary text-xl">⚡</span>
              </div>
              <h3 className="font-semibold text-foreground mb-2">Easy Customization</h3>
              <p className="text-sm text-muted-foreground">
                Fully customizable with our drag-and-drop editor and AI-powered content suggestions
              </p>
            </div>
          </div>
        </div>

        {/* CTA Section */}
        <div className="text-center">
          <h2 className="text-2xl font-bold text-foreground mb-4">Ready to Build Your Resume?</h2>
          <p className="text-muted-foreground mb-6">
            Choose a template and let our AI help you create a resume that gets results
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link href="/builder">
              <Button className="bg-primary hover:bg-primary/90 text-primary-foreground">Start Building Now</Button>
            </Link>
            <Button 
              variant="outline" 
              className="border-border text-foreground bg-transparent"
              onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
            >
              View All Templates
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}

interface TemplateCardProps {
  template: {
    id: string;
    name: string;
    description: string;
    category: string;
    previewImageUrl: string | null;
    usageCount: number;
    blocks: Array<Record<string, unknown>>;
    globalStyles: Record<string, unknown>;
  };
}

function TemplateCard({ template }: TemplateCardProps) {
  const isPopular = template.usageCount > 50; // Mark as popular if used more than 50 times

  return (
    <Card className="bg-card border-border hover:shadow-lg transition-all duration-300 group cursor-pointer">
      <CardHeader className="p-0">
        <div className="relative overflow-hidden rounded-t-lg">
          <img
            src={template.previewImageUrl ?? "/placeholder.svg"}
            alt={template.name}
            className="w-full h-64 object-cover group-hover:scale-105 transition-transform duration-300"
            onError={(e) => {
              (e.target as HTMLImageElement).src = "/placeholder.svg";
            }}
          />
          {isPopular && (
            <Badge className="absolute top-3 left-3 bg-accent text-accent-foreground border-accent/20">
              Popular
            </Badge>
          )}
          <div className="absolute inset-0 bg-black/0 group-hover:bg-black/10 transition-colors duration-300" />
          <div className="absolute inset-0 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity duration-300">
            <Link href={`/templates/${template.id}`}>
              <Button className="bg-primary hover:bg-primary/90 text-primary-foreground">Preview</Button>
            </Link>
          </div>
        </div>
      </CardHeader>
      <CardContent className="p-6">
        <div className="flex items-start justify-between mb-2">
          <CardTitle className="text-lg text-foreground">{template.name}</CardTitle>
          <Badge variant="outline" className="border-border text-muted-foreground text-xs capitalize">
            {template.category}
          </Badge>
        </div>
        <CardDescription className="text-muted-foreground mb-4">{template.description}</CardDescription>
        <div className="flex flex-wrap gap-1 mb-4">
          <Badge
            variant="secondary"
            className="text-xs bg-primary/10 text-primary border-primary/20"
          >
            ATS-Friendly
          </Badge>
          <Badge
            variant="secondary"
            className="text-xs bg-primary/10 text-primary border-primary/20 capitalize"
          >
            {template.category}
          </Badge>
          {isPopular && (
            <Badge
              variant="secondary"
              className="text-xs bg-green-100 text-green-700 border-green-200"
            >
              Popular
            </Badge>
          )}
        </div>
        <div className="flex gap-2">
          <Link href={`/builder?template=${template.id}`} className="flex-1">
            <Button size="sm" className="w-full bg-primary hover:bg-primary/90 text-primary-foreground">
              Use Template
            </Button>
          </Link>
          <Link href={`/templates/${template.id}`}>
            <Button size="sm" variant="outline" className="border-border text-foreground bg-transparent">
              Preview
            </Button>
          </Link>
        </div>
        <div className="mt-3 text-xs text-muted-foreground text-center">
          Used {template.usageCount} times
        </div>
      </CardContent>
    </Card>
  );
}