import type { ReactNode } from "react";
import { motion } from "framer-motion";
import { Leaf } from "lucide-react";
import { Link } from "react-router-dom";

interface Props {
  children: ReactNode;
}

export default function MainLayout({ children }: Props) {
  return (
    <div className="min-h-screen flex flex-col bg-brand-50">
      {/* Header */}
      <motion.header
        initial={{ y: -40, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.5 }}
        className="bg-white/80 backdrop-blur-md border-b border-brand-100 sticky top-0 z-50"
      >
        <div className="max-w-6xl mx-auto px-6 py-4 flex justify-between items-center">
          <Link to="/" className="flex items-center gap-2 group">
            <Leaf className="w-6 h-6 text-brand-600 group-hover:rotate-12 transition-transform" />
            <div>
              <h1 className="text-xl font-semibold text-brand-700 tracking-tight">
                Vera
              </h1>
              <p className="text-xs text-gray-500">
                AI-Powered Skin & Hair Intelligence
              </p>
            </div>
          </Link>

          <nav className="hidden md:flex items-center gap-6 text-sm text-gray-600">
            <Link
              to="/questionnaire/skin"
              className="hover:text-brand-700 transition"
            >
              Skin Analysis
            </Link>
            <Link
              to="/questionnaire/hair"
              className="hover:text-brand-700 transition"
            >
              Hair Analysis
            </Link>
            <Link
              to="/image-analysis"
              className="hover:text-brand-700 transition"
            >
              Image AI
            </Link>
          </nav>
        </div>
      </motion.header>

      {/* Page Content */}
      <main className="flex-1 max-w-6xl mx-auto px-6 py-12 w-full">
        <motion.div
          initial={{ opacity: 0, y: 25 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4 }}
        >
          {children}
        </motion.div>
      </main>

      {/* Footer */}
      <footer className="text-center py-8 text-sm text-gray-500 border-t border-brand-100 bg-white/60 backdrop-blur-sm">
        © {new Date().getFullYear()} Vera. Built with AI precision.
      </footer>
    </div>
  );
}
