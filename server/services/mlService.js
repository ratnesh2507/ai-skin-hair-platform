const axios = require("axios");
const FormData = require("form-data");

// Maps ML model output labels → DB conditionTags
// These must match exactly what your Python model returns as predicted_condition
const SKIN_CONDITION_TO_DB_TAG = {
  oily_skin: "oily_skin",
  dry_skin: "dry_skin",
  normal_skin: "normal_skin",
  acne: "acne",
  combination_skin: "oily_skin", // closest match
  sensitive_skin: "dry_skin", // closest match
};

const HAIR_CONDITION_TO_DB_TAG = {
  oily_hair: "oily_hair",
  dry_hair: "dry_hair",
  normal_hair: "normal_hair",
  damaged_hair: "dry_hair", // closest match
};

exports.predictImage = async (imageBuffer, type = "skin") => {
  if (!imageBuffer) {
    throw new Error("No image buffer provided");
  }

  const endpoint =
    type === "hair"
      ? `${process.env.ML_SERVICE_URL}/predict/hair`
      : `${process.env.ML_SERVICE_URL}/predict/skin`;

  const conditionMap =
    type === "hair" ? HAIR_CONDITION_TO_DB_TAG : SKIN_CONDITION_TO_DB_TAG;

  try {
    const formData = new FormData();
    formData.append("file", imageBuffer, {
      filename: "upload.jpg",
      contentType: "image/jpeg",
    });

    const response = await axios.post(endpoint, formData, {
      headers: formData.getHeaders(),
      timeout: 15000,
    });

    const data = response.data;

    if (!data || !data.predicted_condition) {
      throw new Error("Invalid ML response format");
    }

    // Map the raw ML label directly to a DB conditionTag
    const mappedCondition =
      conditionMap[data.predicted_condition] ?? data.predicted_condition;

    return {
      rawPrediction: data.predicted_condition,
      mappedCondition, // ← ready to use in Product.find()
      confidence: data.confidence,
      allPredictions: data.all_predictions,
      processingTimeMs: data.processing_time_ms,
      timestamp: data.timestamp,
    };
  } catch (error) {
    if (error.code === "ECONNREFUSED") {
      throw new Error(
        "ML service is not reachable. Is the Python server running?",
      );
    }
    if (error.response) {
      throw new Error(
        `ML service responded with ${error.response.status}: ${JSON.stringify(error.response.data)}`,
      );
    }
    console.error("ML Service Error:", error.message);
    throw new Error(`ML prediction failed: ${error.message}`);
  }
};
