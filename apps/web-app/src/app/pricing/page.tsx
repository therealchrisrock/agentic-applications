import Link from "next/link";
import { Button } from "@agentic-applications/ui";
import { ArrowLeftIcon, CheckIcon } from "@heroicons/react/24/outline";

const plans = [
  {
    name: "Free",
    price: "$0",
    description: "Perfect for getting started",
    features: [
      "1 resume template",
      "Basic AI suggestions",
      "PDF export",
      "Community support"
    ],
    cta: "Get Started",
    popular: false
  },
  {
    name: "Pro",
    price: "$9.99",
    period: "/month",
    description: "For serious job seekers",
    features: [
      "All resume templates",
      "Advanced AI personalization",
      "Unlimited PDF exports",
      "ATS optimization",
      "Cover letter generator",
      "Priority support"
    ],
    cta: "Start Free Trial",
    popular: true
  },
  {
    name: "Enterprise",
    price: "Custom",
    description: "For teams and organizations",
    features: [
      "Everything in Pro",
      "Team management",
      "Brand customization",
      "Analytics dashboard",
      "API access",
      "Dedicated support"
    ],
    cta: "Contact Sales",
    popular: false
  }
];

export default function PricingPage() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center bg-gradient-to-b from-[#2e026d] to-[#15162c] text-white">
      <div className="container px-4 py-16 max-w-7xl">
        <Link
          href="/"
          className="absolute top-8 left-8 flex items-center gap-2 text-white/60 hover:text-white transition-colors"
        >
          <ArrowLeftIcon className="w-4 h-4" />
          Back to Home
        </Link>

        <div className="text-center mb-16">
          <h1 className="text-5xl font-extrabold tracking-tight sm:text-[5rem] mb-6">
            Choose Your <span className="text-[hsl(280,100%,70%)]">Plan</span>
          </h1>
          <p className="text-xl text-white/80 max-w-2xl mx-auto">
            Start building professional resumes today. Upgrade anytime as your needs grow.
          </p>
        </div>

        <div className="grid md:grid-cols-3 gap-8 max-w-5xl mx-auto">
          {plans.map((plan) => (
            <div
              key={plan.name}
              className={`relative rounded-2xl p-8 ${
                plan.popular
                  ? "bg-[hsl(280,100%,70%)]/10 border-2 border-[hsl(280,100%,70%)]"
                  : "bg-white/5 border border-white/20"
              } hover:bg-white/10 transition-colors`}
            >
              {plan.popular && (
                <div className="absolute -top-4 left-1/2 -translate-x-1/2">
                  <span className="bg-[hsl(280,100%,70%)] text-white px-4 py-1 rounded-full text-sm font-medium">
                    Most Popular
                  </span>
                </div>
              )}
              
              <div className="text-center mb-8">
                <h3 className="text-2xl font-bold mb-2">{plan.name}</h3>
                <div className="mb-2">
                  <span className="text-4xl font-bold">{plan.price}</span>
                  {plan.period && <span className="text-white/60">{plan.period}</span>}
                </div>
                <p className="text-white/70">{plan.description}</p>
              </div>

              <ul className="space-y-4 mb-8">
                {plan.features.map((feature) => (
                  <li key={feature} className="flex items-center gap-3">
                    <CheckIcon className="w-5 h-5 text-[hsl(280,100%,70%)] flex-shrink-0" />
                    <span className="text-white/90">{feature}</span>
                  </li>
                ))}
              </ul>

              <Link href="/api/auth/signin" className="block w-full">
                <Button
                  className={`w-full py-3 ${
                    plan.popular
                      ? "bg-[hsl(280,100%,70%)] hover:bg-[hsl(280,100%,60%)] text-white"
                      : "bg-white/10 hover:bg-white/20 text-white border border-white/20"
                  }`}
                >
                  {plan.cta}
                </Button>
              </Link>
            </div>
          ))}
        </div>

        <div className="text-center mt-16">
          <p className="text-white/60 mb-4">
            All plans include a 14-day free trial. No credit card required.
          </p>
          <Link
            href="/"
            className="text-[hsl(280,100%,70%)] hover:text-[hsl(280,100%,60%)] transition-colors"
          >
            Have questions? Contact our support team
          </Link>
        </div>
      </div>
    </main>
  );
}