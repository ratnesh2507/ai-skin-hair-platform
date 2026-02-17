import { motion } from "framer-motion";
import { CheckCircle } from "lucide-react";

interface Props {
  title: string;
  description?: string;
}

export default function ConditionCard({ title, description }: Props) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 15 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className="bg-white rounded-2xl border border-brand-100 shadow-sm p-8"
    >
      <div className="flex items-center gap-3 mb-4">
        <CheckCircle className="text-brand-600 w-6 h-6" />
        <h3 className="text-2xl font-semibold text-brand-700">{title}</h3>
      </div>

      {description && <p className="text-gray-600">{description}</p>}
    </motion.div>
  );
}
