import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Menu, X, Leaf, Globe, LogOut, User } from "lucide-react";
import LoginModal from "@/components/auth/LoginModal";
import { isAuthenticated, getCurrentUser, logout as logoutUser } from "@/lib/api/auth";
import { useToast } from "@/hooks/use-toast";

const Navbar = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [language, setLanguage] = useState<"en" | "te">("en");
  const [loginModalOpen, setLoginModalOpen] = useState(false);
  const [user, setUser] = useState(getCurrentUser());
  const { toast } = useToast();

  const handleLoginSuccess = () => {
    setUser(getCurrentUser());
    setLoginModalOpen(false);
  };

  const handleLogout = () => {
    logoutUser();
    setUser(null);
    toast({
      title: "Logged out",
      description: "You have been successfully logged out.",
    });
  };

  const navItems = [
    { label: language === "en" ? "Home" : "హోమ్", href: "#home" },
    { label: language === "en" ? "Features" : "ఫీచర్లు", href: "#features" },
    { label: language === "en" ? "Crops" : "పంటలు", href: "#crops" },
    { label: language === "en" ? "About" : "గురించి", href: "#about" },
  ];

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 bg-card/95 backdrop-blur-md border-b border-border">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <a href="#home" className="flex items-center gap-2 group">
            <div className="w-10 h-10 rounded-lg bg-gradient-hero flex items-center justify-center shadow-md group-hover:shadow-glow transition-shadow duration-300">
              <Leaf className="w-5 h-5 text-primary-foreground" />
            </div>
            <div className="hidden sm:block">
              <span className="font-bold text-lg text-foreground">Krishi Mitra</span>
              <span className="block text-xs text-muted-foreground">
                {language === "en" ? "Fertilizer Advisory" : "ఎరువుల సలహా"}
              </span>
            </div>
          </a>

          {/* Desktop Navigation */}
          <div className="hidden md:flex items-center gap-1">
            {navItems.map((item) => (
              <a
                key={item.href}
                href={item.href}
                className="px-4 py-2 text-sm font-medium text-muted-foreground hover:text-foreground hover:bg-muted rounded-lg transition-colors duration-200"
              >
                {item.label}
              </a>
            ))}
          </div>

          {/* Actions */}
          <div className="flex items-center gap-2">
            {/* Language Toggle */}
            <button
              onClick={() => setLanguage(language === "en" ? "te" : "en")}
              className="flex items-center gap-1.5 px-3 py-1.5 text-sm font-medium text-muted-foreground hover:text-foreground hover:bg-muted rounded-lg transition-colors duration-200"
            >
              <Globe className="w-4 h-4" />
              <span className="hidden sm:inline">{language === "en" ? "తెలుగు" : "English"}</span>
            </button>

            {isAuthenticated() && user ? (
              <div className="hidden sm:flex items-center gap-3">
                <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-muted">
                  <User className="w-4 h-4 text-muted-foreground" />
                  <span className="text-sm font-medium">{user.name}</span>
                </div>
                <Button variant="outline" size="sm" onClick={handleLogout}>
                  <LogOut className="w-4 h-4 mr-2" />
                  {language === "en" ? "Logout" : "లాగ్అవుట్"}
                </Button>
              </div>
            ) : (
              <Button variant="hero" size="sm" className="hidden sm:flex" onClick={() => setLoginModalOpen(true)}>
                {language === "en" ? "Login" : "లాగిన్"}
              </Button>
            )}

            {/* Mobile Menu Button */}
            <button
              onClick={() => setIsOpen(!isOpen)}
              className="md:hidden p-2 text-muted-foreground hover:text-foreground hover:bg-muted rounded-lg transition-colors"
            >
              {isOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          </div>
        </div>

        {/* Mobile Navigation */}
        {isOpen && (
          <div className="md:hidden pb-4 animate-fade-in">
            <div className="flex flex-col gap-1">
              {navItems.map((item) => (
                <a
                  key={item.href}
                  href={item.href}
                  onClick={() => setIsOpen(false)}
                  className="px-4 py-3 text-sm font-medium text-muted-foreground hover:text-foreground hover:bg-muted rounded-lg transition-colors duration-200"
                >
                  {item.label}
                </a>
              ))}
              {isAuthenticated() && user ? (
                <div className="mt-2 space-y-2">
                  <div className="flex items-center gap-2 px-3 py-2 rounded-lg bg-muted">
                    <User className="w-4 h-4 text-muted-foreground" />
                    <span className="text-sm font-medium">{user.name}</span>
                  </div>
                  <Button variant="outline" className="w-full" onClick={handleLogout}>
                    <LogOut className="w-4 h-4 mr-2" />
                    {language === "en" ? "Logout" : "లాగ్అవుట్"}
                  </Button>
                </div>
              ) : (
                <Button variant="hero" className="mt-2 w-full" onClick={() => setLoginModalOpen(true)}>
                  {language === "en" ? "Login" : "లాగిన్"}
                </Button>
              )}
            </div>
          </div>
        )}
      </div>

      <LoginModal open={loginModalOpen} onOpenChange={setLoginModalOpen} onSuccess={handleLoginSuccess} />
    </nav>
  );
};

export default Navbar;
