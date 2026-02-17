import { useLocation, useNavigate } from "react-router-dom";
import MainLayout from "../layouts/MainLayout";
import ConditionCard from "../components/ConditionCard";
import ConfidenceBar from "../components/ConfidenceBar";
import ProductGrid from "../components/ProductGrid";
import FeedbackSelection from "../components/FeedbackSelection";
import ImageAnalytics from "./ImageAnalysis";

export default function Results() {
  const location = useLocation();
  const navigate = useNavigate();

  const data = location.state;

  if (!data) {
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

  const {
    predictedCondition,
    confidence,
    recommendedProducts,
    analysisDetails,
  } = data;

  // Infer mode from analysisDetails shape — backend never sends "mode"
  const isImageMode = !!analysisDetails?.rawPrediction;
  const isSkinQuestionnaire = !!analysisDetails?.skinType;
  const isHairQuestionnaire = !!analysisDetails?.hairType;

  return (
    <MainLayout>
      <div className="max-w-3xl mx-auto py-10 space-y-8">
        {/* Condition */}
        {predictedCondition && (
          <ConditionCard
            title={predictedCondition}
            description="Based on your analysis, this appears to be your dominant condition."
          />
        )}

        {/* Image mode — confidence + ML details */}
        {isImageMode && (
          <>
            {confidence != null && <ConfidenceBar confidence={confidence} />}
            <ImageAnalytics
              rawPrediction={analysisDetails?.rawPrediction}
              processingTimeMs={analysisDetails?.processingTimeMs}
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
                {analysisDetails.skinType}
              </span>
            </p>
            <p>
              Acne Level:{" "}
              <span className="font-medium">{analysisDetails.acneLevel}</span>
            </p>
            <p>
              Sensitivity:{" "}
              <span className="font-medium">{analysisDetails.sensitivity}</span>
            </p>
            <p>
              Pigmentation:{" "}
              <span className="font-medium">
                {analysisDetails.pigmentation}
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
                {analysisDetails.hairType}
              </span>
            </p>
            <p>
              Hair Fall:{" "}
              <span className="font-medium">{analysisDetails.hairFall}</span>
            </p>
            <p>
              Damage:{" "}
              <span className="font-medium">{analysisDetails.damage}</span>
            </p>
            <p>
              Dandruff:{" "}
              <span className="font-medium">{analysisDetails.dandruff}</span>
            </p>
          </div>
        )}

        {/* Products */}
        <ProductGrid products={recommendedProducts ?? []} />

        {/* Feedback */}
        <FeedbackSelection />
      </div>
    </MainLayout>
  );
}
