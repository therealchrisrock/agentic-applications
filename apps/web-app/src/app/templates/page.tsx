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

const templates = [
  {
    id: 1,
    name: "Modern Professional",
    category: "Modern",
    description: "Clean, contemporary design perfect for tech and creative roles",
    tags: ["ATS-Friendly", "Modern", "Tech"],
    preview: "/template-modern-professional.png",
    popular: true,
  },
  {
    id: 2,
    name: "Executive Classic",
    category: "Traditional",
    description: "Timeless design ideal for senior management and executive positions",
    tags: ["Traditional", "Executive", "ATS-Friendly"],
    preview: "/template-executive-classic.png",
    popular: false,
  },
  {
    id: 3,
    name: "Creative Portfolio",
    category: "Creative",
    description: "Eye-catching design for designers, marketers, and creative professionals",
    tags: ["Creative", "Portfolio", "Visual"],
    preview: "/template-creative-portfolio.png",
    popular: true,
  },
  {
    id: 4,
    name: "Minimalist Clean",
    category: "Minimalist",
    description: "Simple, elegant design that focuses on content over decoration",
    tags: ["Minimalist", "Clean", "ATS-Friendly"],
    preview: "/template-minimalist-clean.png",
    popular: false,
  },
  {
    id: 5,
    name: "Tech Specialist",
    category: "Modern",
    description: "Designed specifically for software engineers and tech professionals",
    tags: ["Tech", "Modern", "ATS-Friendly"],
    preview: "/template-tech-specialist.png",
    popular: true,
  },
  {
    id: 6,
    name: "Academic Scholar",
    category: "Traditional",
    description: "Perfect for academic positions, research roles, and educational careers",
    tags: ["Academic", "Traditional", "Research"],
    preview: "/template-academic-scholar.png",
    popular: false,
  },
];

const categories = ["All", "Modern", "Traditional", "Creative", "Minimalist"];

export default function TemplatesPage() {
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
            <Button variant="ghost" size="sm" className="text-foreground">
              Dashboard
            </Button>
            <Button variant="ghost" size="sm" className="text-foreground">
              Job Tracker
            </Button>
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
            <Input placeholder="Search templates..." className="bg-input border-border flex-1" />
            <Button className="bg-primary hover:bg-primary/90 text-primary-foreground">Search</Button>
          </div>
        </div>

        {/* Filter Categories */}
        <div className="flex flex-wrap gap-2 justify-center mb-8">
          {categories.map((category) => (
            <Button
              key={category}
              variant={category === "All" ? "default" : "outline"}
              size="sm"
              className={
                category === "All"
                  ? "bg-primary hover:bg-primary/90 text-primary-foreground"
                  : "border-border text-foreground bg-transparent hover:bg-accent/10"
              }
            >
              {category}
            </Button>
          ))}
        </div>

        {/* Templates Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8 mb-12">
          {templates.map((template) => (
            <Card
              key={template.id}
              className="bg-card border-border hover:shadow-lg transition-all duration-300 group cursor-pointer"
            >
              <CardHeader className="p-0">
                <div className="relative overflow-hidden rounded-t-lg">
                  <img
                    src={template.preview || "/placeholder.svg"}
                    alt={template.name}
                    className="w-full h-64 object-cover group-hover:scale-105 transition-transform duration-300"
                  />
                  {template.popular && (
                    <Badge className="absolute top-3 left-3 bg-accent text-accent-foreground border-accent/20">
                      Popular
                    </Badge>
                  )}
                  <div className="absolute inset-0 bg-black/0 group-hover:bg-black/10 transition-colors duration-300" />
                  <div className="absolute inset-0 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity duration-300">
                    <Button className="bg-primary hover:bg-primary/90 text-primary-foreground">Preview</Button>
                  </div>
                </div>
              </CardHeader>
              <CardContent className="p-6">
                <div className="flex items-start justify-between mb-2">
                  <CardTitle className="text-lg text-foreground">{template.name}</CardTitle>
                  <Badge variant="outline" className="border-border text-muted-foreground text-xs">
                    {template.category}
                  </Badge>
                </div>
                <CardDescription className="text-muted-foreground mb-4">{template.description}</CardDescription>
                <div className="flex flex-wrap gap-1 mb-4">
                  {template.tags.map((tag) => (
                    <Badge
                      key={tag}
                      variant="secondary"
                      className="text-xs bg-primary/10 text-primary border-primary/20"
                    >
                      {tag}
                    </Badge>
                  ))}
                </div>
                <div className="flex gap-2">
                  <Link href="/builder" className="flex-1">
                    <Button size="sm" className="w-full bg-primary hover:bg-primary/90 text-primary-foreground">
                      Use Template
                    </Button>
                  </Link>
                  <Button size="sm" variant="outline" className="border-border text-foreground bg-transparent">
                    Preview
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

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
            <Button variant="outline" className="border-border text-foreground bg-transparent">
              View All Templates
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}