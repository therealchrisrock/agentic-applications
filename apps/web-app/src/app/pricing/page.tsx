import Link from "next/link";
import { Button, Card, CardContent, CardDescription, CardHeader, CardTitle, Badge } from "@agentic-applications/ui";
import { CheckIcon, StarIcon, CreditCardIcon, UsersIcon, SparklesIcon } from "@heroicons/react/24/outline";

const plans = [
  {
    name: "Starter",
    price: "$0",
    period: "/forever",
    description: "Perfect for exploring AI career tools",
    icon: SparklesIcon,
    features: [
      "3 AI CV generations/month",
      "2 basic templates",
      "1 microsite with Agent CV branding",
      "Browser extension (view-only)",
      "Basic profile management",
      "Community support"
    ],
    limitations: [
      "Limited AI credits",
      "Agent CV branding included"
    ],
    cta: "Get Started Free",
    popular: false,
    highlight: false
  },
  {
    name: "Professional",
    price: "$19",
    period: "/month",
    yearlyPrice: "$15",
    description: "For active job seekers",
    icon: StarIcon,
    features: [
      "Unlimited AI CV generations",
      "All premium templates (10+)",
      "Full browser extension with auto-fill",
      "Unlimited microsites",
      "Advanced analytics & visitor tracking",
      "Remove Agent CV branding",
      "Priority support"
    ],
    cta: "Start 14-Day Trial",
    popular: true,
    highlight: true
  },
  {
    name: "Career Accelerator",
    price: "$39",
    period: "/month",
    yearlyPrice: "$29",
    description: "For serious career professionals",
    icon: CreditCardIcon,
    features: [
      "Everything in Professional",
      "100 Premium AI credits/month",
      "Deep job analysis & skill gap reports",
      "Industry-specific optimization",
      "Custom domains for microsites",
      "Advanced SEO tools",
      "Portfolio management",
      "API access (limited)"
    ],
    cta: "Accelerate Career",
    popular: false,
    highlight: false
  },
  {
    name: "Teams",
    price: "$99",
    period: "/month",
    userPrice: "+ $15/user",
    description: "For companies & recruiters",
    icon: UsersIcon,
    features: [
      "Everything in Career Accelerator",
      "Team management & collaboration",
      "Brand customization & white-labeling",
      "Advanced team analytics",
      "Custom integrations & full API",
      "Dedicated account manager",
      "Enterprise SLA & support"
    ],
    cta: "Contact Sales",
    popular: false,
    highlight: false
  }
];

const creditPackages = [
  {
    credits: 20,
    price: "$5",
    bonus: null,
    popular: false
  },
  {
    credits: 100,
    price: "$20",
    bonus: "10% bonus",
    popular: true
  },
  {
    credits: 250,
    price: "$45",
    bonus: "25% bonus",
    popular: false
  }
];

const creditUsage = [
  { action: "Basic CV generation", credits: 1 },
  { action: "Job-specific optimization", credits: 2 },
  { action: "Deep job analysis", credits: 3 },
  { action: "Industry research report", credits: 5 },
  { action: "AI career coaching session", credits: 10 }
];

export default function PricingPage() {
  return (
    <div className="container mx-auto px-4 py-16">
      <div className="text-center mb-16">
        <Badge className="mb-4">
          <SparklesIcon className="w-3 h-3 mr-1" />
          Flexible Pricing Plans
        </Badge>
        <h1 className="text-4xl md:text-6xl font-bold text-foreground mb-6">
          Choose Your <span className="text-primary">Career Plan</span>
        </h1>
        <p className="text-xl text-muted-foreground max-w-3xl mx-auto">
          Complete AI-powered career acceleration platform with intelligent browser extension, 
          personal microsites, and advanced analytics. Start free, upgrade as your career grows.
        </p>
      </div>

      {/* Subscription Plans */}
      <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6 max-w-7xl mx-auto mb-16">
        {plans.map((plan) => {
          const IconComponent = plan.icon;
          return (
            <Card
              key={plan.name}
              className={`relative h-full flex flex-col transition-all duration-300 hover:shadow-lg ${
                plan.popular
                  ? "border-primary shadow-lg scale-105"
                  : ""
              }`}
            >
              {plan.popular && (
                <div className="absolute -top-4 left-1/2 -translate-x-1/2">
                  <Badge className="bg-primary text-primary-foreground px-4 py-1">
                    Most Popular
                  </Badge>
                </div>
              )}
              
              <CardHeader className="text-center">
                <div className="w-12 h-12 bg-primary/10 rounded-full flex items-center justify-center mx-auto mb-4">
                  <IconComponent className="w-6 h-6 text-primary" />
                </div>
                <CardTitle className="text-xl">{plan.name}</CardTitle>
                <div className="mb-2">
                  <span className="text-3xl font-bold text-foreground">{plan.price}</span>
                  {plan.period && <span className="text-muted-foreground text-sm">{plan.period}</span>}
                  {plan.userPrice && <div className="text-muted-foreground text-sm">{plan.userPrice}</div>}
                </div>
                {plan.yearlyPrice && (
                  <div className="text-sm text-primary">
                    Save 20%: ${plan.yearlyPrice}/mo annually
                  </div>
                )}
                <CardDescription>{plan.description}</CardDescription>
              </CardHeader>

              <CardContent className="flex-grow flex flex-col">
                <ul className="space-y-3 mb-6 flex-grow">
                  {plan.features.map((feature) => (
                    <li key={feature} className="flex items-start gap-3">
                      <CheckIcon className="w-4 h-4 text-primary flex-shrink-0 mt-0.5" />
                      <span className="text-muted-foreground text-sm">{feature}</span>
                    </li>
                  ))}
                </ul>

                <Link href="/auth/signup" className="block w-full mt-auto">
                  <Button
                    className="w-full"
                    variant={plan.popular ? "default" : "outline"}
                  >
                    {plan.cta}
                  </Button>
                </Link>
              </CardContent>
            </Card>
          );
        })}
        </div>

      {/* Pay-As-You-Go Credits Section */}
      <div className="max-w-4xl mx-auto mb-16">
        <div className="text-center mb-8">
          <h2 className="text-3xl font-bold text-foreground mb-4">
            Pay-As-You-Go <span className="text-primary">Credits</span>
          </h2>
          <p className="text-muted-foreground">
            Perfect for occasional users who prefer usage-based pricing. Credits never expire.
          </p>
        </div>
        
        <div className="grid md:grid-cols-3 gap-6 mb-8">
          {creditPackages.map((pkg) => (
            <Card
              key={pkg.credits}
              className={`relative text-center transition-all duration-300 hover:shadow-lg ${
                pkg.popular ? "border-primary shadow-lg" : ""
              }`}
            >
              {pkg.popular && (
                <div className="absolute -top-3 left-1/2 -translate-x-1/2">
                  <Badge className="bg-primary text-primary-foreground text-xs">
                    Best Value
                  </Badge>
                </div>
              )}
              
              <CardHeader>
                <CardTitle className="text-2xl">{pkg.credits} Credits</CardTitle>
                <div className="text-3xl font-bold text-primary">{pkg.price}</div>
                {pkg.bonus && (
                  <Badge variant="secondary" className="text-sm">
                    {pkg.bonus}
                  </Badge>
                )}
              </CardHeader>
              <CardContent>
                <Link href="/auth/signup" className="block w-full">
                  <Button className="w-full" variant={pkg.popular ? "default" : "outline"}>
                    Buy Credits
                  </Button>
                </Link>
              </CardContent>
            </Card>
          ))}
        </div>
        
        <Card>
          <CardHeader>
            <CardTitle className="text-center">Credit Usage Examples</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
              {creditUsage.map((usage) => (
                <div key={usage.action} className="flex justify-between items-center p-3 bg-muted rounded-lg">
                  <span className="text-foreground text-sm">{usage.action}</span>
                  <Badge variant="outline">
                    {usage.credits} credit{usage.credits > 1 ? 's' : ''}
                  </Badge>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* FAQ and Support */}
      <div className="text-center">
        <p className="text-muted-foreground mb-4">
          All subscription plans include a 14-day free trial. No credit card required.
        </p>
        <p className="text-muted-foreground mb-6">
          Credits are available for all subscription tiers and never expire. Perfect for advanced AI features.
        </p>
        <Link
          href="/about"
          className="text-primary hover:text-primary/80 transition-colors"
        >
          Have questions about our pricing? Contact our support team
        </Link>
      </div>
    </div>
  );
}