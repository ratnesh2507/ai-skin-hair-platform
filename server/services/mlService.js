const axios = require("axios");
const FormData = require("form-data");

const SKIN_CLASS_MAP = {
  oily_skin: "oily",
  dry_skin: "dry",
  normal_skin: "normal",
  acne: "acne",
};

exports.predictImage = async (imageBuffer) => {
  if (!imageBuffer) {
    throw new Error("No image buffer provided");
  }

  try {
    const formData = new FormData();
    formData.append("file", imageBuffer, {
      filename: "upload.jpg",
      contentType: "image/jpeg",
    });

    const response = await axios.post(
      `${process.env.ML_SERVICE_URL}/predict/skin`,
      formData,
      {
        headers: formData.getHeaders(),
        timeout: 10000,
      },
    );

    const data = response.data;

    if (!data || !data.predicted_condition) {
      throw new Error("Invalid ML response format");
    }

    const mappedCondition =
      SKIN_CLASS_MAP[data.predicted_condition] || data.predicted_condition;

    return {
      rawPrediction: data.predicted_condition,
      mappedCondition,
      confidence: data.confidence,
      allPredictions: data.all_predictions,
      processingTime: data.processing_time_ms,
      timestamp: data.timestamp,
    };
  } catch (error) {
    console.error("ML Service Error:", error.message);
    throw new Error("ML prediction failed");
  }
};
