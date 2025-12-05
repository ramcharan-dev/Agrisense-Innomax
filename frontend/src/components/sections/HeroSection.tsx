import { Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { ArrowRight, Sparkles, TrendingUp, Shield } from "lucide-react";

const HeroSection = () => {
  return (
    <section id="home" className="relative min-h-screen flex items-center pt-16 overflow-hidden">
      {/* Background Pattern */}
      <div className="absolute inset-0 bg-hero-pattern" />
      <div className="absolute top-20 right-10 w-72 h-72 bg-primary/10 rounded-full blur-3xl animate-pulse-slow" />
      <div className="absolute bottom-20 left-10 w-96 h-96 bg-accent/10 rounded-full blur-3xl animate-pulse-slow" style={{ animationDelay: "2s" }} />

      <div className="container mx-auto px-4 relative z-10">
        <div className="grid lg:grid-cols-2 gap-12 items-center">
          {/* Content */}
          <div className="space-y-8">
            {/* Badge */}
            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-primary/10 border border-primary/20 animate-fade-in">
              <Sparkles className="w-4 h-4 text-primary" />
              <span className="text-sm font-medium text-primary">AI-Powered Agriculture</span>
            </div>

            {/* Heading */}
            <div className="space-y-4" style={{ animationDelay: "0.1s" }}>
              <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold leading-tight animate-fade-in" style={{ animationDelay: "0.2s" }}>
                Smart Farming for
                <span className="text-gradient-hero block">Andhra Pradesh</span>
              </h1>
              <p className="text-lg sm:text-xl text-muted-foreground max-w-lg animate-fade-in" style={{ animationDelay: "0.3s" }}>
                Get AI-powered fertilizer recommendations, soil health analysis, and crop management guidance tailored for your fields.
              </p>
            </div>

            {/* CTA Buttons */}
            <div className="flex flex-wrap gap-4 animate-fade-in" style={{ animationDelay: "0.4s" }}>
              <Button variant="hero" size="xl" asChild>
                <Link to="/recommendations">
                  Get Recommendations
                  <ArrowRight className="w-5 h-5" />
                </Link>
              </Button>
              <Button variant="outline" size="xl">
                Learn More
              </Button>
            </div>

            {/* Trust Indicators */}
            <div className="flex flex-wrap gap-6 pt-4 animate-fade-in" style={{ animationDelay: "0.5s" }}>
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <div className="w-8 h-8 rounded-full bg-success/10 flex items-center justify-center">
                  <TrendingUp className="w-4 h-4 text-success" />
                </div>
                <span><strong className="text-foreground">30%</strong> Yield Increase</span>
              </div>
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <div className="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center">
                  <Shield className="w-4 h-4 text-primary" />
                </div>
                <span><strong className="text-foreground">ZREAC</strong> Compliant</span>
              </div>
            </div>
          </div>

          {/* Hero Visual */}
          <div className="relative animate-fade-in" style={{ animationDelay: "0.3s" }}>
            <div className="relative">
              {/* Main Card */}
              <div className="relative bg-card rounded-2xl border border-border shadow-2xl p-6 animate-float">
                {/* Recommendation Preview */}
                <div className="space-y-4">
                  <div className="flex items-center gap-3">
                    <div className="w-12 h-12 rounded-xl bg-gradient-hero flex items-center justify-center">
                      <span className="text-2xl">🌾</span>
                    </div>
                    <div>
                      <h3 className="font-bold text-foreground">Paddy - Kharif</h3>
                      <p className="text-sm text-muted-foreground">Growth Stage: Tillering</p>
                    </div>
                  </div>

                  <div className="h-px bg-border" />

                  {/* NPK Values */}
                  <div className="grid grid-cols-3 gap-3">
                    <div className="text-center p-3 rounded-lg bg-primary/5">
                      <span className="text-2xl font-bold text-primary">120</span>
                      <p className="text-xs text-muted-foreground mt-1">Nitrogen (kg/ha)</p>
                    </div>
                    <div className="text-center p-3 rounded-lg bg-accent/10">
                      <span className="text-2xl font-bold text-accent">60</span>
                      <p className="text-xs text-muted-foreground mt-1">Phosphorus (kg/ha)</p>
                    </div>
                    <div className="text-center p-3 rounded-lg bg-earth/10">
                      <span className="text-2xl font-bold text-earth">40</span>
                      <p className="text-xs text-muted-foreground mt-1">Potassium (kg/ha)</p>
                    </div>
                  </div>

                  <div className="flex items-center gap-2 p-3 rounded-lg bg-success/5 border border-success/20">
                    <Sparkles className="w-4 h-4 text-success" />
                    <span className="text-sm text-success font-medium">AI Confidence: 94%</span>
                  </div>
                </div>
              </div>

              {/* Floating Elements */}
              <div className="absolute -top-4 -right-4 bg-accent text-accent-foreground px-4 py-2 rounded-full text-sm font-bold shadow-lg animate-float" style={{ animationDelay: "1s" }}>
                🌱 25+ Crops
              </div>
              <div className="absolute -bottom-4 -left-4 bg-card border border-border px-4 py-2 rounded-full text-sm font-medium shadow-lg animate-float" style={{ animationDelay: "2s" }}>
                📍 Andhra Pradesh
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};

export default HeroSection;
