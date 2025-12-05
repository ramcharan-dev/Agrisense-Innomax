import { useState, useMemo } from "react";
import { Link } from "react-router-dom";
import Navbar from "@/components/layout/Navbar";
import Footer from "@/components/layout/Footer";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { ArrowLeft, ArrowRight, Check, Leaf, MapPin, Beaker, CloudSun, Sparkles, Loader2, AlertCircle } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { getAIFertilizerRecommendation } from "@/lib/api/recommendations";
import { getCurrentWeather } from "@/lib/api/weather";
import { getIrrigationAdvisory } from "@/lib/api/irrigation";
import type { FertilizerRecommendation } from "@/lib/api/types";
import { getMandalsForDistrict } from "@/lib/data/districts-mandals";

const crops = [
  { id: "paddy", name: "Paddy", telugu: "వరి", emoji: "🌾" },
  { id: "cotton", name: "Cotton", telugu: "పత్తి", emoji: "🌿" },
  { id: "maize", name: "Maize", telugu: "మొక్కజొన్న", emoji: "🌽" },
  { id: "groundnut", name: "Groundnut", telugu: "వేరుశెనగ", emoji: "🥜" },
  { id: "chilli", name: "Chilli", telugu: "మిరప", emoji: "🌶️" },
  { id: "sugarcane", name: "Sugarcane", telugu: "చెరకు", emoji: "🎋" },
  { id: "tomato", name: "Tomato", telugu: "టమోటా", emoji: "🍅" },
  { id: "banana", name: "Banana", telugu: "అరటి", emoji: "🍌" },
];

const growthStages = [
  { id: "seedling", name: "Seedling / Nursery", telugu: "నారు" },
  { id: "vegetative", name: "Vegetative", telugu: "వృద్ధి దశ" },
  { id: "tillering", name: "Tillering", telugu: "పిలకలు" },
  { id: "flowering", name: "Flowering", telugu: "పూత దశ" },
  { id: "grain-filling", name: "Grain Filling", telugu: "గింజ నింపు" },
  { id: "maturity", name: "Maturity", telugu: "పరిపక్వత" },
];

const districts = [
  "Anantapur", "Chittoor", "East Godavari", "Guntur", "Krishna",
  "Kurnool", "Nellore", "Prakasam", "Srikakulam", "Visakhapatnam",
  "Vizianagaram", "West Godavari", "YSR Kadapa"
];

const soilTypes = [
  { id: "clay", name: "Clay Soil", telugu: "బంక మట్టి" },
  { id: "loamy", name: "Loamy Soil", telugu: "గరుగు మట్టి" },
  { id: "sandy", name: "Sandy Soil", telugu: "ఇసుక మట్టి" },
  { id: "red", name: "Red Soil", telugu: "ఎర్ర మట్టి" },
  { id: "black", name: "Black Soil", telugu: "నల్ల మట్టి" },
  { id: "alluvial", name: "Alluvial Soil", telugu: "వాటర్ మట్టి" },
];

const irrigationTypes = [
  { id: "rainfed", name: "Rainfed", telugu: "వర్షాధారం" },
  { id: "canal", name: "Canal", telugu: "కాలువ" },
  { id: "borewell", name: "Borewell", telugu: "బోరు బావి" },
  { id: "drip", name: "Drip Irrigation", telugu: "డ్రిప్ సేద్యం" },
  { id: "sprinkler", name: "Sprinkler", telugu: "స్ప్రింక్లర్" },
];

const steps = [
  { id: 1, title: "Crop Details", icon: Leaf },
  { id: 2, title: "Field Info", icon: MapPin },
  { id: 3, title: "Soil Data", icon: Beaker },
  { id: 4, title: "Results", icon: Sparkles },
];

const Recommendations = () => {
  const [currentStep, setCurrentStep] = useState(1);
  const [formData, setFormData] = useState({
    crop: "",
    growthStage: "",
    season: "kharif",
    district: "",
    mandal: "",
    village: "",
    fieldSize: "",
    irrigationType: "",
    soilType: "",
    nitrogen: "",
    phosphorus: "",
    potassium: "",
    ph: "",
    organicCarbon: "",
  });
  const [showResults, setShowResults] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [recommendations, setRecommendations] = useState<FertilizerRecommendation | null>(null);
  const [weatherData, setWeatherData] = useState<any>(null);
  const [irrigationData, setIrrigationData] = useState<any>(null);

  const updateForm = (field: string, value: string) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
  };

  const nextStep = async () => {
    if (currentStep < 4) {
      // If moving to step 4, fetch recommendations
      if (currentStep === 3) {
        await fetchRecommendations();
      } else {
        setCurrentStep(currentStep + 1);
      }
    }
  };

  const fetchRecommendations = async () => {
    if (!formData.crop || !formData.district || !formData.mandal || !formData.growthStage) {
      setError("Please fill in all required fields (crop, district, mandal, growth stage)");
      return;
    }

    setLoading(true);
    setError(null);

    try {
      // Map crop IDs to backend crop names
      const cropNameMap: Record<string, string> = {
        paddy: "paddy",
        cotton: "cotton",
        maize: "maize",
        groundnut: "groundnut",
        chilli: "chilli",
        sugarcane: "sugarcane",
        tomato: "tomato",
        banana: "banana",
      };

      const cropName = cropNameMap[formData.crop] || formData.crop;
      const areaAcres = parseFloat(formData.fieldSize) || 1.0;

      // Map soil type
      const soilTypeMap: Record<string, string> = {
        clay: "clay_soil",
        loamy: "loamy_soil",
        sandy: "sandy_soil",
        red: "red_soil",
        black: "black_soil",
        alluvial: "alluvial_soil",
      };
      const backendSoilType = soilTypeMap[formData.soilType] || "red_soil";

      // Fetch fertilizer recommendations
      const fertRecommendation = await getAIFertilizerRecommendation({
        crop_type: cropName,
        area_acres: areaAcres,
        soil_n: formData.nitrogen ? parseFloat(formData.nitrogen) : undefined,
        soil_p: formData.phosphorus ? parseFloat(formData.phosphorus) : undefined,
        soil_k: formData.potassium ? parseFloat(formData.potassium) : undefined,
        soil_ph: formData.ph ? parseFloat(formData.ph) : undefined,
        crop_stage: formData.growthStage,
        soil_type: backendSoilType,
        organic_matter: formData.organicCarbon ? parseFloat(formData.organicCarbon) / 100 : 1.0,
        district: formData.district,
        mandal: formData.mandal, // Mandal is now required
      });

      setRecommendations(fertRecommendation);

      // Fetch weather data if district and mandal are available
      if (formData.district && formData.mandal) {
        try {
          const weather = await getCurrentWeather(
            formData.district,
            formData.mandal
          );
          setWeatherData(weather);
        } catch (err) {
          console.warn("Failed to fetch weather data:", err);
        }
      }

      // Fetch irrigation advisory
      if (formData.district && formData.mandal && formData.crop && formData.growthStage) {
        try {
          const irrigation = await getIrrigationAdvisory({
            district: formData.district,
            mandal: formData.mandal,
            crop_type: cropName,
            crop_stage: formData.growthStage,
            soil_type: backendSoilType,
          });
          setIrrigationData(irrigation);
        } catch (err) {
          console.warn("Failed to fetch irrigation data:", err);
        }
      }

      setCurrentStep(4);
      setShowResults(true);
    } catch (err: any) {
      setError(err.message || "Failed to fetch recommendations. Please try again.");
      console.error("Error fetching recommendations:", err);
    } finally {
      setLoading(false);
    }
  };

  const prevStep = () => {
    if (currentStep > 1) setCurrentStep(currentStep - 1);
    if (currentStep === 4) setShowResults(false);
  };

  const selectedCrop = crops.find((c) => c.id === formData.crop);

  // Get mandals for selected district
  const availableMandals = useMemo(() => {
    if (!formData.district) return [];
    return getMandalsForDistrict(formData.district);
  }, [formData.district]);

  return (
    <div className="min-h-screen bg-background">
      <Navbar />
      
      <main className="pt-24 pb-16">
        <div className="container mx-auto px-4">
          {/* Header */}
          <div className="mb-8">
            <Link to="/" className="inline-flex items-center gap-2 text-muted-foreground hover:text-foreground mb-4">
              <ArrowLeft className="w-4 h-4" />
              Back to Home
            </Link>
            <h1 className="text-3xl sm:text-4xl font-bold">
              Get Fertilizer <span className="text-gradient-hero">Recommendations</span>
            </h1>
            <p className="text-muted-foreground mt-2">
              Fill in your crop and field details to receive AI-powered fertilizer advice
            </p>
          </div>

          {/* Progress Steps */}
          <div className="flex items-center justify-between mb-8 max-w-2xl">
            {steps.map((step, index) => (
              <div key={step.id} className="flex items-center">
                <div className={`flex items-center gap-2 ${currentStep >= step.id ? "text-primary" : "text-muted-foreground"}`}>
                  <div className={`w-10 h-10 rounded-full flex items-center justify-center transition-colors ${
                    currentStep > step.id 
                      ? "bg-primary text-primary-foreground" 
                      : currentStep === step.id 
                        ? "bg-primary/10 border-2 border-primary" 
                        : "bg-muted"
                  }`}>
                    {currentStep > step.id ? (
                      <Check className="w-5 h-5" />
                    ) : (
                      <step.icon className="w-5 h-5" />
                    )}
                  </div>
                  <span className="hidden sm:block text-sm font-medium">{step.title}</span>
                </div>
                {index < steps.length - 1 && (
                  <div className={`w-12 sm:w-24 h-0.5 mx-2 ${currentStep > step.id ? "bg-primary" : "bg-muted"}`} />
                )}
              </div>
            ))}
          </div>

          <div className="grid lg:grid-cols-3 gap-8">
            {/* Form Section */}
            <div className="lg:col-span-2">
              <Card variant="elevated">
                <CardHeader>
                  <CardTitle>
                    {currentStep === 1 && "Select Your Crop"}
                    {currentStep === 2 && "Field Information"}
                    {currentStep === 3 && "Soil Data (Optional)"}
                    {currentStep === 4 && "Your Recommendations"}
                  </CardTitle>
                  <CardDescription>
                    {currentStep === 1 && "Choose the crop you're growing and its current growth stage"}
                    {currentStep === 2 && "Tell us about your field location and irrigation"}
                    {currentStep === 3 && "Enter soil test values if available for more accurate recommendations"}
                    {currentStep === 4 && "AI-powered fertilizer recommendations based on your inputs"}
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-6">
                  {/* Step 1: Crop Selection */}
                  {currentStep === 1 && (
                    <>
                      <div>
                        <label className="text-sm font-medium mb-3 block">Select Crop</label>
                        <div className="grid grid-cols-4 gap-3">
                          {crops.map((crop) => (
                            <button
                              key={crop.id}
                              onClick={() => updateForm("crop", crop.id)}
                              className={`p-4 rounded-xl border-2 transition-all duration-300 hover:-translate-y-1 ${
                                formData.crop === crop.id
                                  ? "bg-primary/10 border-primary shadow-md"
                                  : "bg-card border-border hover:border-primary/30"
                              }`}
                            >
                              <span className="text-2xl block mb-1">{crop.emoji}</span>
                              <span className="text-xs font-medium text-foreground block">{crop.name}</span>
                              <span className="text-xs text-muted-foreground">{crop.telugu}</span>
                            </button>
                          ))}
                        </div>
                      </div>

                      <div>
                        <label className="text-sm font-medium mb-3 block">Growth Stage</label>
                        <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                          {growthStages.map((stage) => (
                            <button
                              key={stage.id}
                              onClick={() => updateForm("growthStage", stage.id)}
                              className={`p-3 rounded-lg border-2 text-left transition-all ${
                                formData.growthStage === stage.id
                                  ? "bg-primary/10 border-primary"
                                  : "bg-card border-border hover:border-primary/30"
                              }`}
                            >
                              <span className="text-sm font-medium block">{stage.name}</span>
                              <span className="text-xs text-muted-foreground">{stage.telugu}</span>
                            </button>
                          ))}
                        </div>
                      </div>

                      <div>
                        <label className="text-sm font-medium mb-3 block">Season</label>
                        <div className="flex gap-3">
                          {[
                            { id: "kharif", name: "Kharif (Jun-Oct)", telugu: "ఖరీఫ్" },
                            { id: "rabi", name: "Rabi (Nov-Mar)", telugu: "రబీ" },
                            { id: "summer", name: "Summer (Apr-May)", telugu: "వేసవి" },
                          ].map((s) => (
                            <button
                              key={s.id}
                              onClick={() => updateForm("season", s.id)}
                              className={`flex-1 p-3 rounded-lg border-2 text-center transition-all ${
                                formData.season === s.id
                                  ? "bg-primary/10 border-primary"
                                  : "bg-card border-border hover:border-primary/30"
                              }`}
                            >
                              <span className="text-sm font-medium block">{s.name}</span>
                              <span className="text-xs text-muted-foreground">{s.telugu}</span>
                            </button>
                          ))}
                        </div>
                      </div>
                    </>
                  )}

                  {/* Step 2: Field Info */}
                  {currentStep === 2 && (
                    <>
                      <div>
                        <label className="text-sm font-medium mb-2 block">District *</label>
                        <select
                          value={formData.district}
                          onChange={(e) => {
                            updateForm("district", e.target.value);
                            // Reset mandal when district changes
                            updateForm("mandal", "");
                          }}
                          className="w-full p-3 rounded-lg border-2 border-border bg-card focus:border-primary outline-none transition-colors"
                          required
                        >
                          <option value="">Select your district</option>
                          {districts.map((d) => (
                            <option key={d} value={d}>{d}</option>
                          ))}
                        </select>
                      </div>

                      <div>
                        <label className="text-sm font-medium mb-2 block">Mandal *</label>
                        <select
                          value={formData.mandal}
                          onChange={(e) => updateForm("mandal", e.target.value)}
                          className="w-full p-3 rounded-lg border-2 border-border bg-card focus:border-primary outline-none transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                          disabled={!formData.district || availableMandals.length === 0}
                          required
                        >
                          <option value="">
                            {!formData.district 
                              ? "Select district first" 
                              : availableMandals.length === 0 
                                ? "No mandals available" 
                                : "Select mandal"}
                          </option>
                          {availableMandals.map((mandal) => (
                            <option key={mandal} value={mandal}>{mandal}</option>
                          ))}
                        </select>
                        {formData.district && availableMandals.length === 0 && (
                          <p className="text-xs text-muted-foreground mt-1">
                            No mandals found for this district. Please select a different district.
                          </p>
                        )}
                      </div>

                      <div>
                        <label className="text-sm font-medium mb-2 block">Village</label>
                        <input
                          type="text"
                          value={formData.village}
                          onChange={(e) => updateForm("village", e.target.value)}
                          placeholder="Enter village name"
                          className="w-full p-3 rounded-lg border-2 border-border bg-card focus:border-primary outline-none transition-colors"
                        />
                        <p className="text-xs text-muted-foreground mt-1">
                          Optional: Enter your village name for more accurate recommendations
                        </p>
                      </div>

                      <div>
                        <label className="text-sm font-medium mb-2 block">Field Size (Acres)</label>
                        <input
                          type="number"
                          value={formData.fieldSize}
                          onChange={(e) => updateForm("fieldSize", e.target.value)}
                          placeholder="Enter field size in acres"
                          className="w-full p-3 rounded-lg border-2 border-border bg-card focus:border-primary outline-none transition-colors"
                        />
                      </div>

                      <div>
                        <label className="text-sm font-medium mb-3 block">Irrigation Type</label>
                        <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                          {irrigationTypes.map((type) => (
                            <button
                              key={type.id}
                              onClick={() => updateForm("irrigationType", type.id)}
                              className={`p-3 rounded-lg border-2 text-left transition-all ${
                                formData.irrigationType === type.id
                                  ? "bg-primary/10 border-primary"
                                  : "bg-card border-border hover:border-primary/30"
                              }`}
                            >
                              <span className="text-sm font-medium block">{type.name}</span>
                              <span className="text-xs text-muted-foreground">{type.telugu}</span>
                            </button>
                          ))}
                        </div>
                      </div>
                    </>
                  )}

                  {/* Step 3: Soil Data */}
                  {currentStep === 3 && (
                    <>
                      <div>
                        <label className="text-sm font-medium mb-3 block">Soil Type</label>
                        <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                          {soilTypes.map((type) => (
                            <button
                              key={type.id}
                              onClick={() => updateForm("soilType", type.id)}
                              className={`p-3 rounded-lg border-2 text-left transition-all ${
                                formData.soilType === type.id
                                  ? "bg-primary/10 border-primary"
                                  : "bg-card border-border hover:border-primary/30"
                              }`}
                            >
                              <span className="text-sm font-medium block">{type.name}</span>
                              <span className="text-xs text-muted-foreground">{type.telugu}</span>
                            </button>
                          ))}
                        </div>
                      </div>

                      <div className="p-4 rounded-lg bg-accent/10 border border-accent/30">
                        <h4 className="font-medium text-sm mb-3 flex items-center gap-2">
                          <Beaker className="w-4 h-4 text-accent" />
                          Soil Health Card Values (Optional)
                        </h4>
                        <p className="text-xs text-muted-foreground mb-4">
                          If you have a soil health card, enter the values for more accurate recommendations
                        </p>
                        <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
                          <div>
                            <label className="text-xs font-medium mb-1 block text-muted-foreground">Nitrogen (kg/ha)</label>
                            <input
                              type="number"
                              value={formData.nitrogen}
                              onChange={(e) => updateForm("nitrogen", e.target.value)}
                              placeholder="N"
                              className="w-full p-2 rounded-lg border border-border bg-card focus:border-primary outline-none text-sm"
                            />
                          </div>
                          <div>
                            <label className="text-xs font-medium mb-1 block text-muted-foreground">Phosphorus (kg/ha)</label>
                            <input
                              type="number"
                              value={formData.phosphorus}
                              onChange={(e) => updateForm("phosphorus", e.target.value)}
                              placeholder="P"
                              className="w-full p-2 rounded-lg border border-border bg-card focus:border-primary outline-none text-sm"
                            />
                          </div>
                          <div>
                            <label className="text-xs font-medium mb-1 block text-muted-foreground">Potassium (kg/ha)</label>
                            <input
                              type="number"
                              value={formData.potassium}
                              onChange={(e) => updateForm("potassium", e.target.value)}
                              placeholder="K"
                              className="w-full p-2 rounded-lg border border-border bg-card focus:border-primary outline-none text-sm"
                            />
                          </div>
                          <div>
                            <label className="text-xs font-medium mb-1 block text-muted-foreground">pH Level</label>
                            <input
                              type="number"
                              step="0.1"
                              value={formData.ph}
                              onChange={(e) => updateForm("ph", e.target.value)}
                              placeholder="6.5"
                              className="w-full p-2 rounded-lg border border-border bg-card focus:border-primary outline-none text-sm"
                            />
                          </div>
                          <div>
                            <label className="text-xs font-medium mb-1 block text-muted-foreground">Organic Carbon (%)</label>
                            <input
                              type="number"
                              step="0.1"
                              value={formData.organicCarbon}
                              onChange={(e) => updateForm("organicCarbon", e.target.value)}
                              placeholder="0.5"
                              className="w-full p-2 rounded-lg border border-border bg-card focus:border-primary outline-none text-sm"
                            />
                          </div>
                        </div>
                      </div>
                    </>
                  )}

                  {/* Step 4: Results */}
                  {currentStep === 4 && showResults && (
                    <>
                      {loading && (
                        <div className="flex flex-col items-center justify-center py-12">
                          <Loader2 className="w-8 h-8 animate-spin text-primary mb-4" />
                          <p className="text-muted-foreground">Fetching AI recommendations...</p>
                        </div>
                      )}
                      {error && (
                        <Alert variant="destructive" className="mb-4">
                          <AlertCircle className="h-4 w-4" />
                          <AlertTitle>Error</AlertTitle>
                          <AlertDescription>{error}</AlertDescription>
                        </Alert>
                      )}
                      {!loading && !error && recommendations && (
                        <RecommendationResults
                          formData={formData}
                          selectedCrop={selectedCrop}
                          recommendations={recommendations}
                          weatherData={weatherData}
                          irrigationData={irrigationData}
                        />
                      )}
                    </>
                  )}

                  {/* Navigation Buttons */}
                  <div className="flex justify-between pt-4 border-t border-border">
                    <Button
                      variant="outline"
                      onClick={prevStep}
                      disabled={currentStep === 1}
                    >
                      <ArrowLeft className="w-4 h-4" />
                      Previous
                    </Button>
                    <Button
                      variant="hero"
                      onClick={nextStep}
                      disabled={
                        (currentStep === 1 && (!formData.crop || !formData.growthStage)) ||
                        (currentStep === 2 && (!formData.district || !formData.mandal)) ||
                        loading
                      }
                    >
                      {loading ? (
                        <>
                          <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                          Loading...
                        </>
                      ) : currentStep === 3 ? (
                        "Get Recommendations"
                      ) : currentStep === 4 ? (
                        "Download Report"
                      ) : (
                        <>
                          Next
                          <ArrowRight className="w-4 h-4" />
                        </>
                      )}
                    </Button>
                  </div>
                </CardContent>
              </Card>
            </div>

            {/* Sidebar Summary */}
            <div className="space-y-6">
              <Card variant="highlight">
                <CardHeader>
                  <CardTitle className="text-lg">Your Selection</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  {formData.crop && (
                    <div className="flex items-center gap-3 p-3 rounded-lg bg-card">
                      <span className="text-2xl">{selectedCrop?.emoji}</span>
                      <div>
                        <span className="font-medium block">{selectedCrop?.name}</span>
                        <span className="text-xs text-muted-foreground">{selectedCrop?.telugu}</span>
                      </div>
                    </div>
                  )}
                  {formData.growthStage && (
                    <div className="text-sm">
                      <span className="text-muted-foreground">Stage: </span>
                      <span className="font-medium">{growthStages.find((s) => s.id === formData.growthStage)?.name}</span>
                    </div>
                  )}
                  {formData.district && (
                    <div className="text-sm">
                      <span className="text-muted-foreground">District: </span>
                      <span className="font-medium">{formData.district}</span>
                    </div>
                  )}
                  {formData.mandal && (
                    <div className="text-sm">
                      <span className="text-muted-foreground">Mandal: </span>
                      <span className="font-medium">{formData.mandal}</span>
                    </div>
                  )}
                  {formData.village && (
                    <div className="text-sm">
                      <span className="text-muted-foreground">Village: </span>
                      <span className="font-medium">{formData.village}</span>
                    </div>
                  )}
                  {formData.fieldSize && (
                    <div className="text-sm">
                      <span className="text-muted-foreground">Field Size: </span>
                      <span className="font-medium">{formData.fieldSize} acres</span>
                    </div>
                  )}
                  {formData.soilType && (
                    <div className="text-sm">
                      <span className="text-muted-foreground">Soil: </span>
                      <span className="font-medium">{soilTypes.find((s) => s.id === formData.soilType)?.name}</span>
                    </div>
                  )}
                </CardContent>
              </Card>

              <Card>
                <CardContent className="p-4">
                  <div className="flex items-start gap-3">
                    <div className="w-10 h-10 rounded-lg bg-accent/10 flex items-center justify-center flex-shrink-0">
                      <CloudSun className="w-5 h-5 text-accent" />
                    </div>
                    <div>
                      <h4 className="font-medium text-sm">Weather Data</h4>
                      <p className="text-xs text-muted-foreground mt-1">
                        Weather conditions will be automatically fetched based on your district selection
                      </p>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          </div>
        </div>
      </main>
      
      <Footer />
    </div>
  );
};

// Results Component
const RecommendationResults = ({
  formData,
  selectedCrop,
  recommendations,
  weatherData,
  irrigationData,
}: {
  formData: any;
  selectedCrop: any;
  recommendations: FertilizerRecommendation;
  weatherData?: any;
  irrigationData?: any;
}) => {
  const fieldSize = parseFloat(formData.fieldSize) || 1;

  return (
    <div className="space-y-6">
      {/* AI Confidence */}
      {recommendations.confidence && (
        <div className="flex items-center gap-3 p-4 rounded-lg bg-success/5 border border-success/20">
          <Sparkles className="w-5 h-5 text-success" />
          <div>
            <span className="font-medium text-success">
              AI Confidence: {Math.round(recommendations.confidence * 100)}%
            </span>
            <p className="text-xs text-muted-foreground">Based on regional data and crop requirements</p>
          </div>
        </div>
      )}

      {/* Weather Data */}
      {weatherData && weatherData.weather && (
        <div className="p-4 rounded-lg bg-accent/5 border border-accent/20">
          <h4 className="font-semibold mb-2 flex items-center gap-2">
            <CloudSun className="w-4 h-4" />
            Current Weather
          </h4>
          <div className="grid grid-cols-3 gap-4 text-sm">
            <div>
              <span className="text-muted-foreground">Temperature</span>
              <p className="font-medium">{weatherData.weather.temperature}°C</p>
            </div>
            <div>
              <span className="text-muted-foreground">Humidity</span>
              <p className="font-medium">{weatherData.weather.humidity}%</p>
            </div>
            <div>
              <span className="text-muted-foreground">Rainfall</span>
              <p className="font-medium">{weatherData.weather.rainfall} mm</p>
            </div>
          </div>
        </div>
      )}

      {/* Irrigation Advisory */}
      {irrigationData && (
        <div className="p-4 rounded-lg bg-primary/5 border border-primary/20">
          <h4 className="font-semibold mb-2">Irrigation Advisory</h4>
          <p className="text-sm text-muted-foreground mb-2">{irrigationData.recommendation}</p>
          {irrigationData.irrigation_needed && (
            <p className="text-sm">
              <strong>Status:</strong> {irrigationData.soil_moisture_status}
            </p>
          )}
        </div>
      )}

      {/* Main Fertilizers */}
      {recommendations.fertilizers && recommendations.fertilizers.length > 0 && (
        <div>
          <h4 className="font-semibold mb-3 flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-primary" />
            Recommended Fertilizers
          </h4>
          <div className="space-y-3">
            {recommendations.fertilizers.map((fert, index) => (
              <div key={fert.name || index} className="p-4 rounded-lg bg-primary/5 border border-primary/20">
                <div className="flex justify-between items-start mb-2">
                  <span className="font-medium">{fert.name}</span>
                  <span className="text-lg font-bold text-primary">
                    {(parseFloat(String(fert.dosage)) * fieldSize).toFixed(0)} {fert.unit?.split('/')[0] || 'kg'}
                  </span>
                </div>
                {fert.timing && (
                  <p className="text-xs text-muted-foreground">
                    <strong>When:</strong> {fert.timing}
                  </p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Organic Recommendations */}
      {recommendations.organic && recommendations.organic.length > 0 && (
        <div>
          <h4 className="font-semibold mb-3 flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-success" />
            Organic Alternatives (ZREAC Compliant)
          </h4>
          <div className="space-y-3">
            {recommendations.organic.map((org, index) => (
              <div key={org.name || index} className="p-4 rounded-lg bg-success/5 border border-success/20">
                <div className="flex justify-between items-start mb-2">
                  <span className="font-medium">{org.name}</span>
                  <span className="text-lg font-bold text-success">
                    {(parseFloat(String(org.dosage)) * fieldSize).toFixed(1)} {org.unit?.split('/')[0] || 'kg'}
                  </span>
                </div>
                {org.timing && (
                  <p className="text-xs text-muted-foreground">
                    <strong>When:</strong> {org.timing}
                  </p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Micronutrients */}
      {recommendations.micronutrients && recommendations.micronutrients.length > 0 && (
        <div>
          <h4 className="font-semibold mb-3 flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-accent" />
            Micronutrients
          </h4>
          <div className="grid grid-cols-2 gap-3">
            {recommendations.micronutrients.map((micro, index) => (
              <div key={micro.name || index} className="p-3 rounded-lg bg-accent/5 border border-accent/20">
                <span className="text-sm font-medium block">{micro.name}</span>
                <span className="text-lg font-bold text-accent">
                  {(parseFloat(String(micro.dosage)) * fieldSize).toFixed(0)} {micro.unit?.split('/')[0] || 'kg'}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Additional Recommendations */}
      {recommendations.recommendations && recommendations.recommendations.length > 0 && (
        <div>
          <h4 className="font-semibold mb-3 flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-primary" />
            Additional Recommendations
          </h4>
          <ul className="space-y-2">
            {recommendations.recommendations.map((rec, index) => (
              <li key={index} className="text-sm text-muted-foreground flex items-start gap-2">
                <span className="text-primary mt-1">•</span>
                <span>{rec}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Cost Estimate */}
      <div className="p-4 rounded-lg bg-muted">
        <h4 className="font-semibold mb-2">Estimated Cost</h4>
        <div className="flex justify-between items-center">
          <span className="text-muted-foreground">For {fieldSize} acre(s)</span>
          <span className="text-2xl font-bold text-foreground">
            {recommendations.total_cost
              ? `₹${(recommendations.total_cost * fieldSize).toLocaleString()}`
              : `₹${(fieldSize * 3500).toLocaleString()}`}
          </span>
        </div>
        <p className="text-xs text-muted-foreground mt-2">
          *Prices may vary based on local market rates
        </p>
      </div>
    </div>
  );
};

export default Recommendations;
