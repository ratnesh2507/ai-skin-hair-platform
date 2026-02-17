import { useNavigate } from "react-router-dom";
import MainLayout from "../layouts/MainLayout";
import ConditionCard from "../components/ConditionCard";
import ConfidenceBar from "../components/ConfidenceBar";
import ProductGrid from "../components/ProductGrid";
import FeedbackSelection from "../components/FeedbackSelection";
import ImageAnalytics from "./ImageAnalysis";
import { useAnalysisStore } from "../store/analysisStore";

export default function Results() {
  const { mode, predictedCondition, confidence, products, analysisDetails } =
    useAnalysisStore();
  const navigate = useNavigate();

  if (!predictedCondition) {
    return (
      <MainLayout>
        <div className="text-center py-20">
          <h2 className="text-xl font-semibold mb-4">
            No analysis data found.
          </h2>
          <button
            onClick={() => navigate("/")}
            className="px-6 py-3 bg-brand-600 text-white rounded-xl"
          >
            Go Back Home
          </button>
        </div>
      </MainLayout>
    );
  }

  const isImageMode = mode === "image";
  const isSkinQuestionnaire =
    mode === "questionnaire" && !!(analysisDetails as any)?.skinType;
  const isHairQuestionnaire =
    mode === "questionnaire" && !!(analysisDetails as any)?.hairType;

  return (
    <MainLayout>
      <div className="max-w-3xl mx-auto py-10 space-y-8">
        {/* Condition */}
        <ConditionCard
          title={predictedCondition}
          description="Based on your analysis, this appears to be your dominant condition."
        />

        {/* Image mode — confidence + ML details */}
        {isImageMode && (
          <>
            {confidence != null && <ConfidenceBar confidence={confidence} />}
            <ImageAnalytics
              rawPrediction={(analysisDetails as any)?.rawPrediction}
              processingTimeMs={(analysisDetails as any)?.processingTimeMs}
            />
          </>
        )}

        {/* Skin questionnaire breakdown */}
        {isSkinQuestionnaire && (
          <div className="bg-white border border-brand-100 rounded-2xl shadow-sm p-6 space-y-2 text-sm text-gray-700">
            <h3 className="font-semibold text-brand-700 mb-3">
              Skin Analysis Breakdown
            </h3>
            <p>
              Skin Type:{" "}
              <span className="font-medium capitalize">
                {(analysisDetails as any).skinType}
              </span>
            </p>
            <p>
              Acne Level:{" "}
              <span className="font-medium">
                {(analysisDetails as any).acneLevel}
              </span>
            </p>
            <p>
              Sensitivity:{" "}
              <span className="font-medium">
                {(analysisDetails as any).sensitivity}
              </span>
            </p>
            <p>
              Pigmentation:{" "}
              <span className="font-medium">
                {(analysisDetails as any).pigmentation}
              </span>
            </p>
          </div>
        )}

        {/* Hair questionnaire breakdown */}
        {isHairQuestionnaire && (
          <div className="bg-white border border-brand-100 rounded-2xl shadow-sm p-6 space-y-2 text-sm text-gray-700">
            <h3 className="font-semibold text-brand-700 mb-3">
              Hair Analysis Breakdown
            </h3>
            <p>
              Hair Type:{" "}
              <span className="font-medium capitalize">
                {(analysisDetails as any).hairType}
              </span>
            </p>
            <p>
              Hair Fall:{" "}
              <span className="font-medium">
                {(analysisDetails as any).hairFall}
              </span>
            </p>
            <p>
              Damage:{" "}
              <span className="font-medium">
                {(analysisDetails as any).damage}
              </span>
            </p>
            <p>
              Dandruff:{" "}
              <span className="font-medium">
                {(analysisDetails as any).dandruff}
              </span>
            </p>
          </div>
        )}

        {/* Products */}
        <ProductGrid products={products ?? []} />

        {/* Feedback */}
        <FeedbackSelection />
      </div>
    </MainLayout>
  );
}
