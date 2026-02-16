const Submission = require("../models/Submission");

exports.getAnalytics = async (req, res) => {
  try {
    const totalSubmissions = await Submission.countDocuments();
    const skinCount = await Submission.countDocuments({ type: "skin" });
    const hairCount = await Submission.countDocuments({ type: "hair" });

    const conditionStats = await Submission.aggregate([
      {
        $group: {
          _id: "$predictedCondition",
          count: { $sum: 1 },
        },
      },
    ]);

    res.json({
      totalSubmissions,
      skinCount,
      hairCount,
      conditionStats,
    });
  } catch (err) {
    res.status(500).json({ message: err.message });
  }
};
