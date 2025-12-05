import { useState } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { ChevronRight } from "lucide-react";

const crops = [
  { name: "Paddy", telugu: "వరి", emoji: "🌾", color: "bg-primary/10", borderColor: "border-primary/30" },
  { name: "Cotton", telugu: "పత్తి", emoji: "🌿", color: "bg-secondary", borderColor: "border-secondary-foreground/20" },
  { name: "Maize", telugu: "మొక్కజొన్న", emoji: "🌽", color: "bg-accent/10", borderColor: "border-accent/30" },
  { name: "Groundnut", telugu: "వేరుశెనగ", emoji: "🥜", color: "bg-earth/10", borderColor: "border-earth/30" },
  { name: "Chilli", telugu: "మిరప", emoji: "🌶️", color: "bg-destructive/10", borderColor: "border-destructive/30" },
  { name: "Sugarcane", telugu: "చెరకు", emoji: "🎋", color: "bg-success/10", borderColor: "border-success/30" },
  { name: "Tomato", telugu: "టమోటా", emoji: "🍅", color: "bg-destructive/10", borderColor: "border-destructive/30" },
  { name: "Banana", telugu: "అరటి", emoji: "🍌", color: "bg-accent/10", borderColor: "border-accent/30" },
];

const CropsSection = () => {
  const [selectedCrop, setSelectedCrop] = useState(crops[0]);

  return (
    <section id="crops" className="py-24">
      <div className="container mx-auto px-4">
        <div className="grid lg:grid-cols-2 gap-12 items-center">
          {/* Content */}
          <div className="space-y-8">
            <div>
              <span className="inline-block px-4 py-1.5 rounded-full bg-accent/10 text-accent-foreground text-sm font-medium mb-4">
                Crop Support
              </span>
              <h2 className="text-3xl sm:text-4xl font-bold mb-4">
                Tailored for
                <span className="text-gradient-warm"> 25+ Crops</span>
              </h2>
              <p className="text-muted-foreground text-lg">
                Get crop-specific recommendations for all major crops grown in Andhra Pradesh, from paddy to cotton, chillies to groundnuts.
              </p>
            </div>

            {/* Crop Grid */}
            <div className="grid grid-cols-4 gap-3">
              {crops.map((crop) => (
                <button
                  key={crop.name}
                  onClick={() => setSelectedCrop(crop)}
                  className={`p-4 rounded-xl border-2 transition-all duration-300 hover:-translate-y-1 ${
                    selectedCrop.name === crop.name
                      ? `${crop.color} ${crop.borderColor} shadow-md`
                      : "bg-card border-border hover:border-primary/30"
                  }`}
                >
                  <span className="text-2xl block mb-1">{crop.emoji}</span>
                  <span className="text-xs font-medium text-foreground block">{crop.name}</span>
                </button>
              ))}
            </div>

            <Button variant="hero" size="lg">
              View All Crops
              <ChevronRight className="w-5 h-5" />
            </Button>
          </div>

          {/* Selected Crop Card */}
          <Card variant="feature" className="overflow-hidden">
            <div className={`h-48 ${selectedCrop.color} flex items-center justify-center`}>
              <span className="text-8xl animate-float">{selectedCrop.emoji}</span>
            </div>
            <CardContent className="p-6 space-y-4">
              <div>
                <h3 className="text-2xl font-bold">{selectedCrop.name}</h3>
                <p className="text-lg text-muted-foreground">{selectedCrop.telugu}</p>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="p-4 rounded-lg bg-muted">
                  <span className="text-sm text-muted-foreground">Season</span>
                  <p className="font-semibold text-foreground">Kharif / Rabi</p>
                </div>
                <div className="p-4 rounded-lg bg-muted">
                  <span className="text-sm text-muted-foreground">Duration</span>
                  <p className="font-semibold text-foreground">120-150 days</p>
                </div>
              </div>

              <div className="p-4 rounded-lg bg-primary/5 border border-primary/20">
                <p className="text-sm text-primary font-medium">
                  ✨ AI recommendations available for all growth stages
                </p>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </section>
  );
};

export default CropsSection;
