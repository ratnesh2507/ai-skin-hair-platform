import { useState } from "react";
import { ThumbsUp, ThumbsDown } from "lucide-react";
import toast from "react-hot-toast";

export default function FeedbackSelection() {
  const [submitted, setSubmitted] = useState(false);

  const handleFeedback = async (value: boolean) => {
    try {
      // Example payload
      console.log("User feedback:", value);

      // TODO: Replace with real API call
      // await axios.post("/feedback", { accurate: value });

      setSubmitted(true);
      toast.success("Thanks for your feedback!");
    } catch (err) {
      toast.error("Something went wrong. Try again.");
    }
  };

  if (submitted) {
    return (
      <div className="bg-brand-50 border border-brand-200 rounded-xl p-4 text-center text-brand-700">
        We appreciate your feedback 💚
      </div>
    );
  }

  return (
    <div className="bg-white rounded-2xl border border-brand-100 shadow-sm p-6">
      <h4 className="text-sm text-gray-600 mb-4">
        Did this analysis feel accurate?
      </h4>

      <div className="flex gap-4">
        <button
          onClick={() => handleFeedback(true)}
          className="flex items-center gap-2 px-4 py-2 rounded-lg border border-brand-200 hover:bg-brand-100 transition"
        >
          <ThumbsUp className="w-4 h-4 text-brand-600" />
          Yes
        </button>

        <button
          onClick={() => handleFeedback(false)}
          className="flex items-center gap-2 px-4 py-2 rounded-lg border border-brand-200 hover:bg-brand-100 transition"
        >
          <ThumbsDown className="w-4 h-4 text-brand-600" />
          Not Really
        </button>
      </div>
    </div>
  );
}
