const cloudinary = require("../config/cloudinary");
const Submission = require("../models/Submission");
const Product = require("../models/Product");
const { analyzeSkin } = require("../services/expertSystem");
const { predictImage } = require("../services/mlService");

exports.submitQuestionnaire = async (req, res) => {
  try {
    const { type, answers } = req.body;

    if (!type || !answers)
      return res.status(400).json({ message: "Missing fields" });

    const predictedCondition = analyzeSkin(answers);

    const recommendedProducts = await Product.find({
      category: type,
      conditionTags: predictedCondition,
    });

    await Submission.create({
      userId: req.user.id,
      type,
      answers,
      predictedCondition,
      recommendedProducts: recommendedProducts.map((p) => p._id),
    });

    res.json({
      predictedCondition,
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

    const predictedCondition = await predictImage(req.file.buffer);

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
      conditionTags: predictedCondition,
    });

    await Submission.create({
      userId: req.user.id,
      type: type || "skin",
      predictedCondition,
      recommendedProducts: recommendedProducts.map((p) => p._id),
      imageUrl: result.secure_url,
    });

    res.json({
      predictedCondition,
      imageUrl: result.secure_url,
      recommendedProducts,
    });
  } catch (err) {
    res.status(500).json({ message: err.message });
  }
};
