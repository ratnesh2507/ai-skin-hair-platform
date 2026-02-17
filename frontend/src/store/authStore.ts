import { create } from "zustand";
import axiosInstance from "../api/axiosInstance";
import toast from "react-hot-toast";

interface User {
  id: string;
  name: string;
  role: "user" | "admin";
}

interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  loading: boolean;

  register: (name: string, email: string, password: string) => Promise<void>;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  loadUserFromStorage: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  token: null,
  isAuthenticated: false,
  loading: false,

  loadUserFromStorage: () => {
    const token = localStorage.getItem("vera_token");
    const user = localStorage.getItem("vera_user");

    if (token && user) {
      set({
        token,
        user: JSON.parse(user),
        isAuthenticated: true,
      });
    }
  },

  register: async (name, email, password) => {
    try {
      set({ loading: true });

      const res = await axiosInstance.post("/auth/register", {
        name,
        email,
        password,
      });

      localStorage.setItem("vera_token", res.data.token);
      localStorage.setItem("vera_user", JSON.stringify(res.data.user));

      set({
        user: res.data.user,
        token: res.data.token,
        isAuthenticated: true,
        loading: false,
      });

      toast.success("Welcome to Vera 💚");
    } catch (err: any) {
      toast.error(err.response?.data?.message || "Registration failed");
      set({ loading: false });
    }
  },

  login: async (email, password) => {
    try {
      set({ loading: true });

      const res = await axiosInstance.post("/auth/login", {
        email,
        password,
      });

      localStorage.setItem("vera_token", res.data.token);
      localStorage.setItem("vera_user", JSON.stringify(res.data.user));

      set({
        user: res.data.user,
        token: res.data.token,
        isAuthenticated: true,
        loading: false,
      });

      toast.success("Login successful 💚");
    } catch (err: any) {
      toast.error(err.response?.data?.message || "Login failed");
      set({ loading: false });
    }
  },

  logout: () => {
    localStorage.removeItem("vera_token");
    localStorage.removeItem("vera_user");

    set({
      user: null,
      token: null,
      isAuthenticated: false,
    });

    toast("Logged out");
  },
}));
