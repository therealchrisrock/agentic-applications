import Link from "next/link";
import { Button, Badge, Card, CardContent, CardDescription, CardHeader, CardTitle } from "@agentic-applications/ui";
import { CheckIcon, SparklesIcon, Globe, Chrome, BarChart3, Zap } from "lucide-react";

const features = [
  {
    icon: Chrome,
    title: "Seamless Browser Integration",
    description: "Works directly on Indeed, LinkedIn, and major job boards. Analyze postings, generate tailored CVs, and auto-fill applications without ever leaving the page."
  },
  {
    icon: Zap,
    title: "Automated CV Optimization", 
    description: "AI tailors your CV for each specific role, maximizing ATS scores and increasing interview chances by up to 300%."
  },
  {
    icon: BarChart3,
    title: "Career Success Analytics",
    description: "Track applications, monitor success rates, and get data-driven insights to continuously improve your job search strategy."
  },
  {
    icon: Globe,
    title: "Personal Microsite Generator",
    description: "Create your own professional website with a personalized subdomain (e.g., john-smith.agentcv.com) showcasing your portfolio and establishing your online presence."
  }
];

export default function AboutPage() {
  return (
    <div className="container mx-auto px-4 py-16">
      {/* Hero Section */}
      <div className="text-center mb-16">
        <Badge className="mb-4">
          <SparklesIcon className="w-3 h-3 mr-1" />
          About Agent CV
        </Badge>
        <h1 className="text-4xl md:text-6xl font-bold text-foreground mb-6">
          Revolutionizing <span className="text-primary">Career Success</span>
        </h1>
        <p className="text-xl text-muted-foreground max-w-3xl mx-auto">
          The complete AI-powered career acceleration platform with an intelligent 
          browser extension that transforms how professionals approach their job search.
        </p>
      </div>

      {/* Mission Section */}
      <div className="max-w-4xl mx-auto mb-16">
        <div className="text-center mb-12">
          <h2 className="text-3xl font-bold text-foreground mb-4">Our Mission</h2>
          <p className="text-lg text-muted-foreground max-w-3xl mx-auto">
            Experience the future of job searching with our intelligent browser extension that works 
            as you browse job boards. Instantly analyze postings, auto-generate tailored CVs, fill 
            applications with optimized data, and manage your professional presence—all without leaving the job site.
          </p>
        </div>
      </div>

      {/* Features Section */}
      <div className="mb-16">
        <div className="text-center mb-12">
          <h2 className="text-3xl font-bold text-foreground mb-4">
            The Complete Career Acceleration Suite
          </h2>
          <p className="text-muted-foreground max-w-2xl mx-auto">
            Our platform combines cutting-edge AI with seamless browser integration to accelerate your career growth.
          </p>
        </div>
        
        <div className="grid md:grid-cols-2 gap-8 max-w-6xl mx-auto">
          {features.map((feature) => {
            const IconComponent = feature.icon;
            return (
              <Card key={feature.title} className="h-full">
                <CardHeader>
                  <div className="w-12 h-12 bg-primary/10 rounded-lg flex items-center justify-center mb-4">
                    <IconComponent className="w-6 h-6 text-primary" />
                  </div>
                  <CardTitle>{feature.title}</CardTitle>
                </CardHeader>
                <CardContent>
                  <CardDescription className="text-base">
                    {feature.description}
                  </CardDescription>
                </CardContent>
              </Card>
            );
          })}
        </div>
      </div>

      {/* CTA Section */}
      <div className="text-center">
        <Card className="max-w-2xl mx-auto p-8">
          <CardHeader>
            <CardTitle className="text-2xl">Ready to Accelerate Your Career?</CardTitle>
            <CardDescription className="text-lg">
              Join thousands of professionals who have transformed their job search with Agent CV.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link href="/auth/signup">
                <Button size="lg">
                  Get Started Today
                </Button>
              </Link>
              <Link href="/pricing">
                <Button size="lg" variant="outline">
                  View Pricing
                </Button>
              </Link>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}