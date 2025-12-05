const stats = [
  { value: "10,000+", label: "Farmers Served", sublabel: "రైతులు" },
  { value: "25+", label: "Crop Varieties", sublabel: "పంటలు" },
  { value: "85%", label: "Disease Detection Accuracy", sublabel: "వ్యాధి గుర్తింపు" },
  { value: "30%", label: "Average Yield Increase", sublabel: "దిగుబడి పెరుగుదల" },
];

const StatsSection = () => {
  return (
    <section className="py-16 bg-gradient-hero relative overflow-hidden">
      {/* Background Decoration */}
      <div className="absolute inset-0 opacity-10">
        <div className="absolute top-0 left-1/4 w-64 h-64 bg-primary-foreground rounded-full blur-3xl" />
        <div className="absolute bottom-0 right-1/4 w-96 h-96 bg-primary-foreground rounded-full blur-3xl" />
      </div>

      <div className="container mx-auto px-4 relative z-10">
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-8">
          {stats.map((stat, index) => (
            <div
              key={stat.label}
              className="text-center animate-fade-in"
              style={{ animationDelay: `${index * 0.1}s` }}
            >
              <div className="text-4xl sm:text-5xl font-extrabold text-primary-foreground mb-2">
                {stat.value}
              </div>
              <div className="text-primary-foreground/90 font-medium">{stat.label}</div>
              <div className="text-primary-foreground/60 text-sm">{stat.sublabel}</div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
};

export default StatsSection;
