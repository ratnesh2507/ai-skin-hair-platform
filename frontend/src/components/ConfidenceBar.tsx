import { motion } from "framer-motion";

interface Props {
  confidence: number; // 0 to 1
}

export default function ConfidenceBar({ confidence }: Props) {
  const percentage = Math.round(confidence * 100);

  return (
    <div className="bg-white rounded-2xl border border-brand-100 shadow-sm p-6">
      <h4 className="text-sm text-gray-600 mb-2">Model Confidence</h4>

      <div className="w-full bg-brand-100 rounded-full h-3 overflow-hidden">
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${percentage}%` }}
          transition={{ duration: 0.6 }}
          className="h-full bg-brand-600 rounded-full"
        />
      </div>

      <p className="text-sm mt-2 text-brand-700 font-medium">{percentage}%</p>
    </div>
  );
}
