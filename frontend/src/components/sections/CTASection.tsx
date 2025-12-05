import { Button } from "@/components/ui/button";
import { ArrowRight, Smartphone, Shield, Clock } from "lucide-react";

const CTASection = () => {
  return (
    <section id="about" className="py-24 relative overflow-hidden">
      <div className="absolute inset-0 bg-hero-pattern opacity-50" />
      
      <div className="container mx-auto px-4 relative z-10">
        <div className="max-w-4xl mx-auto text-center">
          <span className="inline-block px-4 py-1.5 rounded-full bg-primary/10 text-primary text-sm font-medium mb-6">
            Government of Andhra Pradesh Initiative
          </span>
          
          <h2 className="text-3xl sm:text-4xl lg:text-5xl font-bold mb-6">
            Ready to Transform
            <span className="text-gradient-hero block mt-2">Your Farming Practice?</span>
          </h2>
          
          <p className="text-lg text-muted-foreground mb-10 max-w-2xl mx-auto">
            Join thousands of farmers across Andhra Pradesh who are already using AI-powered insights to improve their yields and practice sustainable agriculture.
          </p>

          {/* Features Pills */}
          <div className="flex flex-wrap justify-center gap-4 mb-10">
            <div className="flex items-center gap-2 px-4 py-2 rounded-full bg-card border border-border">
              <Smartphone className="w-4 h-4 text-primary" />
              <span className="text-sm font-medium">Available in Telugu</span>
            </div>
            <div className="flex items-center gap-2 px-4 py-2 rounded-full bg-card border border-border">
              <Shield className="w-4 h-4 text-success" />
              <span className="text-sm font-medium">ZREAC Compliant</span>
            </div>
            <div className="flex items-center gap-2 px-4 py-2 rounded-full bg-card border border-border">
              <Clock className="w-4 h-4 text-accent" />
              <span className="text-sm font-medium">Real-time Updates</span>
            </div>
          </div>

          {/* CTA Buttons */}
          <div className="flex flex-wrap justify-center gap-4">
            <Button variant="hero" size="xl">
              Start Analysis
              <ArrowRight className="w-5 h-5" />
            </Button>
            <Button variant="outline" size="xl">
              Contact Support
            </Button>
          </div>

          <p className="text-sm text-muted-foreground mt-6">
            No registration required for basic recommendations
          </p>
        </div>
      </div>
    </section>
  );
};

export default CTASection;
