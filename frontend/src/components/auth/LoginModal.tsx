import { useState } from "react";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Loader2, AlertCircle } from "lucide-react";
import { login, register, type LoginRequest, type RegisterRequest } from "@/lib/api/auth";
import { useToast } from "@/hooks/use-toast";

interface LoginModalProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onSuccess?: () => void;
}

const LoginModal = ({ open, onOpenChange, onSuccess }: LoginModalProps) => {
  const [activeTab, setActiveTab] = useState<"login" | "register">("login");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const { toast } = useToast();

  // Login form state
  const [loginData, setLoginData] = useState<LoginRequest>({
    phone: "",
    password: "",
  });

  // Register form state
  const [registerData, setRegisterData] = useState<RegisterRequest>({
    phone: "",
    name: "",
    password: "",
    email: "",
    role: "farmer",
    language: "en",
    village: "",
    mandal: "",
    district: "",
  });

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);

    try {
      await login(loginData);
      toast({
        title: "Login successful",
        description: "Welcome back!",
      });
      onOpenChange(false);
      onSuccess?.();
    } catch (err: any) {
      setError(err.message || "Login failed. Please check your credentials.");
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);

    try {
      await register(registerData);
      toast({
        title: "Registration successful",
        description: "Account created successfully! Please login.",
      });
      // Switch to login tab after successful registration
      setActiveTab("login");
      setLoginData({ phone: registerData.phone, password: "" });
    } catch (err: any) {
      setError(err.message || "Registration failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const updateLoginField = (field: keyof LoginRequest, value: string) => {
    setLoginData((prev) => ({ ...prev, [field]: value }));
  };

  const updateRegisterField = (field: keyof RegisterRequest, value: string) => {
    setRegisterData((prev) => ({ ...prev, [field]: value }));
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[500px]">
        <DialogHeader>
          <DialogTitle>Welcome to Krishi Mitra</DialogTitle>
          <DialogDescription>
            Login to your account or create a new one to get started
          </DialogDescription>
        </DialogHeader>

        <Tabs value={activeTab} onValueChange={(v) => setActiveTab(v as "login" | "register")} className="w-full">
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger value="login">Login</TabsTrigger>
            <TabsTrigger value="register">Register</TabsTrigger>
          </TabsList>

          {error && (
            <Alert variant="destructive" className="mt-4">
              <AlertCircle className="h-4 w-4" />
              <AlertDescription>{error}</AlertDescription>
            </Alert>
          )}

          {/* Login Tab */}
          <TabsContent value="login" className="space-y-4 mt-4">
            <form onSubmit={handleLogin} className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="login-phone">Phone Number</Label>
                <Input
                  id="login-phone"
                  type="tel"
                  placeholder="Enter your phone number"
                  value={loginData.phone}
                  onChange={(e) => updateLoginField("phone", e.target.value)}
                  required
                  minLength={10}
                  maxLength={15}
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="login-password">Password</Label>
                <Input
                  id="login-password"
                  type="password"
                  placeholder="Enter your password"
                  value={loginData.password}
                  onChange={(e) => updateLoginField("password", e.target.value)}
                  required
                  minLength={6}
                />
              </div>

              <Button type="submit" className="w-full" disabled={loading}>
                {loading ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Logging in...
                  </>
                ) : (
                  "Login"
                )}
              </Button>
            </form>
          </TabsContent>

          {/* Register Tab */}
          <TabsContent value="register" className="space-y-4 mt-4">
            <form onSubmit={handleRegister} className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="register-name">Full Name *</Label>
                <Input
                  id="register-name"
                  type="text"
                  placeholder="Enter your full name"
                  value={registerData.name}
                  onChange={(e) => updateRegisterField("name", e.target.value)}
                  required
                  minLength={2}
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="register-phone">Phone Number *</Label>
                <Input
                  id="register-phone"
                  type="tel"
                  placeholder="Enter your phone number"
                  value={registerData.phone}
                  onChange={(e) => updateRegisterField("phone", e.target.value)}
                  required
                  minLength={10}
                  maxLength={15}
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="register-email">Email (Optional)</Label>
                <Input
                  id="register-email"
                  type="email"
                  placeholder="Enter your email"
                  value={registerData.email || ""}
                  onChange={(e) => updateRegisterField("email", e.target.value)}
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="register-password">Password *</Label>
                <Input
                  id="register-password"
                  type="password"
                  placeholder="Minimum 6 characters"
                  value={registerData.password}
                  onChange={(e) => updateRegisterField("password", e.target.value)}
                  required
                  minLength={6}
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="register-district">District</Label>
                  <Input
                    id="register-district"
                    type="text"
                    placeholder="District"
                    value={registerData.district || ""}
                    onChange={(e) => updateRegisterField("district", e.target.value)}
                  />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="register-mandal">Mandal</Label>
                  <Input
                    id="register-mandal"
                    type="text"
                    placeholder="Mandal"
                    value={registerData.mandal || ""}
                    onChange={(e) => updateRegisterField("mandal", e.target.value)}
                  />
                </div>
              </div>

              <div className="space-y-2">
                <Label htmlFor="register-village">Village</Label>
                <Input
                  id="register-village"
                  type="text"
                  placeholder="Village"
                  value={registerData.village || ""}
                  onChange={(e) => updateRegisterField("village", e.target.value)}
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="register-role">Role</Label>
                <select
                  id="register-role"
                  value={registerData.role}
                  onChange={(e) => updateRegisterField("role", e.target.value as "farmer" | "officer" | "admin")}
                  className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  <option value="farmer">Farmer</option>
                  <option value="officer">Officer</option>
                  <option value="admin">Admin</option>
                </select>
              </div>

              <Button type="submit" className="w-full" disabled={loading}>
                {loading ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Registering...
                  </>
                ) : (
                  "Register"
                )}
              </Button>
            </form>
          </TabsContent>
        </Tabs>
      </DialogContent>
    </Dialog>
  );
};

export default LoginModal;

