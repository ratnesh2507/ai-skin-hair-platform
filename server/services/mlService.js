const axios = require("axios");
const FormData = require("form-data");
exports.predictImage = async (imageBuffer) => {
  try {
    const formData = new FormData();
    formData.append("file", imageBuffer, {
      filename: "image.jpg",
    });

    const response = await axios.post(
      "http://localhost:8000/predict",
      formData,
      { headers: formData.getHeaders() },
    );

    return response.data.predicted_condition;
  } catch (error) {
    console.error("ML Service Error:", error.message);
    return "normal"; // fallback condition
  }
};
