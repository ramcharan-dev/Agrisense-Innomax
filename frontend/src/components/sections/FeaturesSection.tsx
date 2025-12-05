import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Beaker, Leaf, CloudSun, Bug, Satellite, BarChart3 } from "lucide-react";

const features = [
  {
    icon: Beaker,
    title: "AI Fertilizer Recommendations",
    description: "ML-powered recommendations based on soil health, weather, and crop requirements with precise dosage calculations.",
    color: "text-primary",
    bgColor: "bg-primary/10",
  },
  {
    icon: Leaf,
    title: "Soil Health Analysis",
    description: "Comprehensive NPK analysis, soil health card generation, and organic matter assessment for optimal yields.",
    color: "text-success",
    bgColor: "bg-success/10",
  },
  {
    icon: Bug,
    title: "Disease Detection",
    description: "CNN-based plant disease recognition from leaf images with real-time identification and treatment recommendations.",
    color: "text-destructive",
    bgColor: "bg-destructive/10",
  },
  {
    icon: CloudSun,
    title: "Weather Intelligence",
    description: "Real-time weather data integration with 14-day forecasts and seasonal planting advice.",
    color: "text-accent",
    bgColor: "bg-accent/10",
  },
  {
    icon: Satellite,
    title: "Satellite Monitoring",
    description: "NDVI calculations, fertility indices, and field health assessment from satellite imagery.",
    color: "text-earth",
    bgColor: "bg-earth/10",
  },
  {
    icon: BarChart3,
    title: "Yield Estimation",
    description: "Growth stage detection and harvest timing predictions using computer vision models.",
    color: "text-primary",
    bgColor: "bg-primary/10",
  },
];

const FeaturesSection = () => {
  return (
    <section id="features" className="py-24 bg-muted/30">
      <div className="container mx-auto px-4">
        {/* Header */}
        <div className="text-center max-w-2xl mx-auto mb-16">
          <span className="inline-block px-4 py-1.5 rounded-full bg-primary/10 text-primary text-sm font-medium mb-4">
            Powerful Features
          </span>
          <h2 className="text-3xl sm:text-4xl font-bold mb-4">
            Everything You Need for
            <span className="text-gradient-hero"> Smart Farming</span>
          </h2>
          <p className="text-muted-foreground text-lg">
            Leverage AI, machine learning, and satellite data to optimize your agricultural practices and increase yields.
          </p>
        </div>

        {/* Features Grid */}
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((feature, index) => (
            <Card
              key={feature.title}
              variant="feature"
              className="group animate-fade-in"
              style={{ animationDelay: `${index * 0.1}s` }}
            >
              <CardHeader>
                <div className={`w-14 h-14 rounded-xl ${feature.bgColor} flex items-center justify-center mb-4 group-hover:scale-110 transition-transform duration-300`}>
                  <feature.icon className={`w-7 h-7 ${feature.color}`} />
                </div>
                <CardTitle className="text-xl">{feature.title}</CardTitle>
              </CardHeader>
              <CardContent>
                <CardDescription className="text-base leading-relaxed">
                  {feature.description}
                </CardDescription>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </section>
  );
};

export default FeaturesSection;
