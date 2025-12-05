import { Leaf, Mail, Phone, MapPin } from "lucide-react";

const Footer = () => {
  return (
    <footer className="bg-foreground text-background py-16">
      <div className="container mx-auto px-4">
        <div className="grid md:grid-cols-4 gap-10 mb-12">
          {/* Brand */}
          <div className="md:col-span-2">
            <div className="flex items-center gap-2 mb-4">
              <div className="w-10 h-10 rounded-lg bg-primary flex items-center justify-center">
                <Leaf className="w-5 h-5 text-primary-foreground" />
              </div>
              <div>
                <span className="font-bold text-lg">Krishi Mitra</span>
                <span className="block text-xs text-background/60">AI Fertilizer Advisory</span>
              </div>
            </div>
            <p className="text-background/70 max-w-md mb-6">
              Empowering Andhra Pradesh farmers with AI-powered agricultural insights for sustainable farming and improved yields.
            </p>
            <div className="flex items-center gap-2 text-sm text-background/60">
              <span>A Government of Andhra Pradesh Initiative</span>
            </div>
          </div>

          {/* Quick Links */}
          <div>
            <h4 className="font-bold mb-4">Quick Links</h4>
            <ul className="space-y-2">
              {["Home", "Features", "Crops", "Soil Health", "Weather"].map((link) => (
                <li key={link}>
                  <a href="#" className="text-background/70 hover:text-background transition-colors">
                    {link}
                  </a>
                </li>
              ))}
            </ul>
          </div>

          {/* Contact */}
          <div>
            <h4 className="font-bold mb-4">Contact</h4>
            <ul className="space-y-3">
              <li className="flex items-center gap-2 text-background/70">
                <Mail className="w-4 h-4" />
                <span className="text-sm">support@krishimitra.ap.gov.in</span>
              </li>
              <li className="flex items-center gap-2 text-background/70">
                <Phone className="w-4 h-4" />
                <span className="text-sm">1800-XXX-XXXX (Toll Free)</span>
              </li>
              <li className="flex items-start gap-2 text-background/70">
                <MapPin className="w-4 h-4 mt-0.5" />
                <span className="text-sm">Department of Agriculture<br />Amaravati, Andhra Pradesh</span>
              </li>
            </ul>
          </div>
        </div>

        <div className="border-t border-background/10 pt-8 flex flex-col sm:flex-row justify-between items-center gap-4">
          <p className="text-sm text-background/50">
            © 2024 Krishi Mitra. All rights reserved.
          </p>
          <div className="flex gap-6 text-sm text-background/50">
            <a href="#" className="hover:text-background transition-colors">Privacy Policy</a>
            <a href="#" className="hover:text-background transition-colors">Terms of Service</a>
            <a href="#" className="hover:text-background transition-colors">Help Center</a>
          </div>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
