import MainLayout from "../layouts/MainLayout";
import ConditionCard from "../components/ConditionCard";
import ConfidenceBar from "../components/ConfidenceBar";
import ProductGrid from "../components/ProductGrid";
import FeedbackSelection from "../components/FeedbackSelection";
import ImageAnalytics from "./ImageAnalysis";

export default function Results() {
  // TODO: Replace with store data
  const mode = "image";
  const primaryCondition = "Oily Skin";
  const confidence = 0.87;

  const products = [
    { id: "1", name: "Oil Control Cleanser", price: 399 },
    { id: "2", name: "Mattifying Moisturizer", price: 499 },
  ];

  return (
    <MainLayout>
      <div className="space-y-8">
        <ConditionCard
          title={primaryCondition}
          description="Based on your analysis, this appears to be your dominant condition."
        />

        {mode === "image" && (
          <>
            <ConfidenceBar confidence={confidence} />
            <ImageAnalytics rawPrediction="oily_skin" processingTimeMs={142} />
          </>
        )}

        <ProductGrid products={products} />

        <FeedbackSelection />
      </div>
    </MainLayout>
  );
}
