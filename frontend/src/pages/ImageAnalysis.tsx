interface Props {
  rawPrediction?: string;
  processingTimeMs?: number;
}

export default function ImageAnalytics({
  rawPrediction,
  processingTimeMs,
}: Props) {
  return (
    <div className="bg-white rounded-2xl border border-brand-100 shadow-sm p-6">
      <h4 className="text-sm text-gray-600 mb-3">Image Analysis Details</h4>

      <div className="text-sm text-gray-700 space-y-2">
        {rawPrediction && (
          <p>
            Raw Prediction:{" "}
            <span className="text-brand-700 font-medium">{rawPrediction}</span>
          </p>
        )}

        {processingTimeMs && (
          <p>
            Processing Time:{" "}
            <span className="text-brand-700 font-medium">
              {processingTimeMs} ms
            </span>
          </p>
        )}
      </div>
    </div>
  );
}
