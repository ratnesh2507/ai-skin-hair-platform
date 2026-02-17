import { useState } from "react";
import MainLayout from "../layouts/MainLayout";
import { motion, AnimatePresence } from "framer-motion";
import { Sparkles, Upload, X } from "lucide-react";
import { Link, useNavigate } from "react-router-dom";

export default function Dashboard() {
  const [open, setOpen] = useState(false);
  const navigate = useNavigate();

  const handleNavigate = (path: string) => {
    setOpen(false);
    navigate(path);
  };

  return (
    <MainLayout>
      <div className="text-center max-w-3xl mx-auto">
        <motion.h2
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.2 }}
          className="text-4xl md:text-5xl font-semibold text-brand-700 tracking-tight"
        >
          Intelligent Skin & Hair Analysis
        </motion.h2>

        <p className="mt-6 text-gray-600 text-lg">
          Personalized insights powered by advanced AI models trained
          specifically for dermatological understanding.
        </p>

        <div className="mt-10 flex flex-col sm:flex-row justify-center gap-4">
          {/* Open Modal Instead */}
          <button
            onClick={() => setOpen(true)}
            className="flex items-center justify-center gap-2 px-8 py-3 rounded-xl bg-brand-600 text-white font-medium hover:bg-brand-700 transition shadow-sm"
          >
            <Sparkles className="w-5 h-5" />
            Start Questionnaire
          </button>

          <Link
            to="/image-analysis"
            className="flex items-center justify-center gap-2 px-8 py-3 rounded-xl border border-brand-200 bg-white text-brand-700 font-medium hover:bg-brand-100 transition"
          >
            <Upload className="w-5 h-5" />
            Try Image AI
          </Link>
        </div>
      </div>

      {/* Modal */}
      <AnimatePresence>
        {open && (
          <>
            {/* Backdrop */}
            <motion.div
              className="fixed inset-0 bg-black/40 backdrop-blur-sm z-40"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setOpen(false)}
            />

            {/* Modal Card */}
            <motion.div
              className="fixed inset-0 flex items-center justify-center z-50 p-4"
              initial={{ opacity: 0, scale: 0.9, y: 20 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.9, y: 20 }}
              transition={{ duration: 0.2 }}
            >
              <div
                className="bg-white rounded-2xl shadow-xl w-full max-w-md p-6 relative"
                onClick={(e) => e.stopPropagation()}
              >
                {/* Close Button */}
                <button
                  onClick={() => setOpen(false)}
                  className="absolute top-4 right-4 text-gray-400 hover:text-gray-600"
                >
                  <X className="w-5 h-5" />
                </button>

                <h3 className="text-xl font-semibold text-brand-700 mb-6 text-center">
                  Choose Questionnaire Type
                </h3>

                <div className="flex flex-col gap-4">
                  <button
                    onClick={() => handleNavigate("/questionnaire/skin")}
                    className="w-full py-3 rounded-xl bg-brand-600 text-white font-medium hover:bg-brand-700 transition"
                  >
                    Skin Questionnaire
                  </button>

                  <button
                    onClick={() => handleNavigate("/questionnaire/hair")}
                    className="w-full py-3 rounded-xl border border-brand-200 text-brand-700 font-medium hover:bg-brand-100 transition"
                  >
                    Hair Questionnaire
                  </button>
                </div>
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>
    </MainLayout>
  );
}
