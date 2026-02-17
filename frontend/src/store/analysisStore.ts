import { create } from "zustand";
import { persist } from "zustand/middleware";

export type AnalysisMode = "image" | "questionnaire";

export interface Product {
  id: string;
  name: string;
  price: number;
  image?: string;
}

export interface AnalysisDetails {
  rawPrediction?: string;
  processingTimeMs?: number;
  scores?: Record<string, number>;
}

interface AnalysisState {
  mode: AnalysisMode | null;
  predictedCondition: string | null;
  confidence: number | null;
  products: Product[];
  analysisDetails?: AnalysisDetails | null;

  setAnalysis: (data: {
    mode: AnalysisMode;
    predictedCondition: string;
    confidence: number;
    products: Product[];
    analysisDetails?: AnalysisDetails;
  }) => void;

  clearAnalysis: () => void;
}

export const useAnalysisStore = create<AnalysisState>()(
  persist(
    (set) => ({
      mode: null,
      predictedCondition: null,
      confidence: null,
      products: [],
      analysisDetails: null,

      setAnalysis: (data) =>
        set({
          mode: data.mode,
          predictedCondition: data.predictedCondition,
          confidence: data.confidence,
          products: data.products,
          analysisDetails: data.analysisDetails || null,
        }),

      clearAnalysis: () =>
        set({
          mode: null,
          predictedCondition: null,
          confidence: null,
          products: [],
          analysisDetails: null,
        }),
    }),
    {
      name: "vera-analysis-storage",
    },
  ),
);
