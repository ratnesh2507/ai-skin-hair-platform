import { create } from "zustand";
import { persist } from "zustand/middleware";

export type AnalysisMode = "image" | "questionnaire";

export interface Product {
  _id: string;
  name: string;
  category: "skin" | "hair";
  conditionTags: string[];
  description: string;
  price: number;
  imageUrl: string;
}

export interface SkinAnalysisDetails {
  skinType: string;
  acneLevel: "None" | "Mild" | "Moderate" | "Severe";
  sensitivity: "Low" | "Moderate" | "High";
  pigmentation: "Low" | "Medium" | "High";
  rawScores: Record<string, number>;
}

export interface HairAnalysisDetails {
  hairType: string;
  hairFall: "Low" | "Moderate" | "Severe";
  damage: "Low" | "Moderate" | "High";
  dandruff: "None" | "Mild" | "Severe";
  rawScores: Record<string, number>;
}

export type AnalysisDetails = SkinAnalysisDetails | HairAnalysisDetails;

interface AnalysisState {
  mode: AnalysisMode | null;
  predictedCondition: string | null;
  confidence: number | null;
  products: Product[];
  analysisDetails: AnalysisDetails | null;

  setAnalysis: (data: {
    mode: AnalysisMode;
    predictedCondition: string;
    confidence?: number;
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
          confidence: data.confidence ?? null,
          products: data.products,
          analysisDetails: data.analysisDetails ?? null,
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
