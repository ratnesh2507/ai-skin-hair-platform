const cloudinary = require("../config/cloudinary");
const Submission = require("../models/Submission");
const Product = require("../models/Product");
const calculateSkinScore = require("../services/skinScoringService");
const calculateHairScore = require("../services/hairScoringService");
const { predictImage } = require("../services/mlService");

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

    // Use main classification as product filter
    const conditionTag = type === "skin" ? result.skinType : result.hairType;

    const recommendedProducts = await Product.find({
      category: type,
      conditionTags: conditionTag,
    });

    const submission = await Submission.create({
      userId: req.user.id,
      type,
      answers,
      predictedCondition: conditionTag,
      recommendedProducts: recommendedProducts.map((p) => p._id),
      analysisDetails: result, // FULL structured scoring stored
    });

    res.json({
      predictedCondition: conditionTag,
      analysisDetails: result,
      recommendedProducts,
    });
  } catch (err) {
    res.status(500).json({ message: err.message });
  }
};

exports.submitImage = async (req, res) => {
  try {
    if (!req.file)
      return res.status(400).json({ message: "No image uploaded" });

    const { type } = req.body;

    const prediction = await predictImage(req.file.buffer);

    const result = await new Promise((resolve, reject) => {
      const stream = cloudinary.uploader.upload_stream(
        { folder: "ai-skin-hair" },
        (error, result) => {
          if (error) reject(error);
          else resolve(result);
        },
      );
      stream.end(req.file.buffer);
    });

    const recommendedProducts = await Product.find({
      conditionTags: prediction.mappedCondition,
    });

    await Submission.create({
      userId: req.user.id,
      type: type || "skin",
      predictedCondition: prediction.rawPrediction,
      analysisDetails: prediction, // Store full ML response
      recommendedProducts: recommendedProducts.map((p) => p._id),
      imageUrl: result.secure_url,
    });

    res.json({
      predictedCondition: prediction.rawPrediction,
      confidence: prediction.confidence,
      imageUrl: result.secure_url,
      recommendedProducts,
    });
  } catch (err) {
    res.status(500).json({ message: err.message });
  }
};
