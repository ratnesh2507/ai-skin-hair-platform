const cloudinary = require("../config/cloudinary");
const Submission = require("../models/Submission");
const Product = require("../models/Product");
const calculateSkinScore = require("../services/skinScoringService");
const calculateHairScore = require("../services/hairScoringService");
const { predictImage } = require("../services/mlService");

// ─── Questionnaire: scoring output → DB conditionTag ─────────────────────────
const skinTagMap = {
  oily: "oily_skin",
  dry: "dry_skin",
  normal: "normal_skin",
  combination: "oily_skin",
  sensitive: "dry_skin",
  acne: "acne",
};

const hairTagMap = {
  oily: "oily_hair",
  dry: "dry_hair",
  normal: "normal_hair",
};

// ─── Questionnaire submission ─────────────────────────────────────────────────
exports.submitQuestionnaire = async (req, res) => {
  try {
    const { type, answers } = req.body;

    if (!type || !answers)
      return res.status(400).json({ message: "Missing fields" });

    let result;
    if (type === "skin") {
      result = calculateSkinScore(answers);
    } else if (type === "hair") {
      result = calculateHairScore(answers);
    } else {
      return res.status(400).json({ message: "Invalid type" });
    }

    // Map the predicted type to the exact conditionTag used in products collection
    const rawType = type === "skin" ? result.skinType : result.hairType;
    const conditionTag =
      type === "skin" ? skinTagMap[rawType] : hairTagMap[rawType];

    if (!conditionTag) {
      return res
        .status(400)
        .json({ message: `No product tag mapped for: ${rawType}` });
    }

    const products = await Product.find({
      category: type,
      conditionTags: conditionTag,
    });

    await Submission.create({
      userId: req.user.id,
      type,
      answers,
      predictedCondition: conditionTag,
      recommendedProducts: products.map((p) => p._id),
      analysisDetails: result,
    });

    res.json({
      predictedCondition: conditionTag,
      analysisDetails: result,
      products,
    });
  } catch (err) {
    console.error("submitQuestionnaire error:", err);
    res.status(500).json({ message: err.message });
  }
};

// ─── Image submission ─────────────────────────────────────────────────────────
exports.submitImage = async (req, res) => {
  console.log("--- submitImage hit ---");
  console.log(
    "req.file:",
    req.file ? `${req.file.originalname} (${req.file.size} bytes)` : "MISSING",
  );
  console.log("req.body.type:", req.body.type);
  console.log("ML_SERVICE_URL:", process.env.ML_SERVICE_URL);
  try {
    if (!req.file)
      return res.status(400).json({ message: "No image uploaded" });

    const type = req.body.type || "skin";

    // 1. Run ML prediction — pass type so mlService hits the right endpoint
    const prediction = await predictImage(req.file.buffer, type);

    // 2. prediction.mappedCondition is already a valid DB conditionTag (e.g. "oily_skin")
    const conditionTag = prediction.mappedCondition;

    if (!conditionTag) {
      return res.status(400).json({
        message: `No DB tag could be mapped for prediction: ${prediction.rawPrediction}`,
      });
    }

    // 3. Upload image to Cloudinary
    const cloudinaryResult = await new Promise((resolve, reject) => {
      const stream = cloudinary.uploader.upload_stream(
        { folder: "ai-skin-hair" },
        (error, result) => {
          if (error) reject(error);
          else resolve(result);
        },
      );
      stream.end(req.file.buffer);
    });

    // 4. Fetch matching products using the mapped DB tag
    const products = await Product.find({
      category: type,
      conditionTags: conditionTag,
    });

    // 5. Save submission
    await Submission.create({
      userId: req.user.id,
      type,
      predictedCondition: conditionTag,
      analysisDetails: prediction,
      recommendedProducts: products.map((p) => p._id),
      imageUrl: cloudinaryResult.secure_url,
    });

    res.json({
      predictedCondition: conditionTag,
      confidence: prediction.confidence,
      imageUrl: cloudinaryResult.secure_url,
      analysisDetails: {
        rawPrediction: prediction.rawPrediction,
        processingTimeMs: prediction.processingTimeMs,
        allPredictions: prediction.allPredictions,
      },
      products,
    });
  } catch (err) {
    console.error("submitImage error:", err);
    res.status(500).json({ message: err.message });
  }
};
