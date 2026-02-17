import { useState } from "react";
import { motion } from "framer-motion";
import MainLayout from "../layouts/MainLayout";
import { CheckCircle } from "lucide-react";
import { skinQuestions } from "../data/skinQuestions";
import { useNavigate } from "react-router-dom";
import toast from "react-hot-toast";
import axios from "../api/axiosInstance";
import { useAnalysisStore } from "../store/analysisStore";

type Answers = {
  [key: string]: string;
};

export default function QuestionnaireSkin() {
  const [answers, setAnswers] = useState<Answers>({});
  const navigate = useNavigate();

  const handleSelect = (questionId: string, value: string) => {
    setAnswers((prev) => ({
      ...prev,
      [questionId]: value,
    }));
  };

  const handleSubmit = async () => {
    if (Object.keys(answers).length !== skinQuestions.length) {
      toast.error("Please answer all questions.");
      return;
    }

    try {
      const res = await axios.post("/submissions/questionnaire", {
        type: "skin",
        answers,
      });

      useAnalysisStore.getState().setAnalysis({
        mode: "questionnaire",
        predictedCondition: res.data.predictedCondition,
        confidence: res.data.confidence,
        products: res.data.products,
        analysisDetails: res.data.analysisDetails,
      });

      toast.success("Analysis Complete!");

      navigate("/results");
    } catch (error: any) {
      toast.error(error.response?.data?.message || "Something went wrong");
    }
  };

  return (
    <MainLayout>
      <motion.div
        initial={{ opacity: 0, y: 15 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3 }}
        className="max-w-3xl mx-auto py-10"
      >
        <h2 className="text-3xl font-semibold text-brand-700 mb-8 text-center">
          Skin Analysis Questionnaire
        </h2>

        <div className="space-y-8">
          {skinQuestions.map((q, index) => (
            <div
              key={q.id}
              className="bg-white border border-brand-100 rounded-2xl shadow-sm p-6"
            >
              <h3 className="font-medium text-gray-800 mb-4">
                {index + 1}. {q.question}
              </h3>

              <div className="space-y-3">
                {q.options.map((option) => {
                  const selected = answers[q.id] === option.value;

                  return (
                    <button
                      key={option.value}
                      onClick={() => handleSelect(q.id, option.value)}
                      className={`w-full flex items-center justify-between px-4 py-3 rounded-xl border transition text-sm ${
                        selected
                          ? "bg-brand-600 text-white border-brand-600"
                          : "bg-white border-brand-200 hover:bg-brand-50"
                      }`}
                    >
                      {option.label}
                      {selected && <CheckCircle className="w-4 h-4 ml-2" />}
                    </button>
                  );
                })}
              </div>
            </div>
          ))}
        </div>

        <div className="mt-10 text-center">
          <button
            onClick={handleSubmit}
            className="px-8 py-3 rounded-xl bg-brand-600 text-white font-medium hover:bg-brand-700 transition shadow-sm"
          >
            Submit Analysis
          </button>
        </div>
      </motion.div>
    </MainLayout>
  );
}
