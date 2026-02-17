import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import MainLayout from "../layouts/MainLayout";
import { useAuthStore } from "../store/authStore";

export default function Login() {
  const login = useAuthStore((state) => state.login);
  const loading = useAuthStore((state) => state.loading);
  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    await login(email, password);
    navigate("/");
  };

  return (
    <MainLayout>
      <div className="max-w-md mx-auto bg-white rounded-2xl border border-brand-100 shadow-sm p-8">
        <h2 className="text-2xl font-semibold text-brand-700 mb-6">
          Login to Vera
        </h2>

        <form onSubmit={handleSubmit} className="space-y-4">
          <input
            type="email"
            placeholder="Email"
            className="w-full p-3 border border-brand-200 rounded-xl focus:ring-2 focus:ring-brand-300 focus:outline-none"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />

          <input
            type="password"
            placeholder="Password"
            className="w-full p-3 border border-brand-200 rounded-xl focus:ring-2 focus:ring-brand-300 focus:outline-none"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />

          <button
            disabled={loading}
            className="w-full bg-brand-600 text-white py-3 rounded-xl hover:bg-brand-700 transition"
          >
            {loading ? "Logging in..." : "Login"}
          </button>
        </form>

        <p className="mt-6 text-sm text-gray-600">
          Don't have an account?{" "}
          <Link to="/signup" className="text-brand-700 font-medium">
            Register
          </Link>
        </p>
      </div>
    </MainLayout>
  );
}
