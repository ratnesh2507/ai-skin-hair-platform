const mongoose = require("mongoose");

const submissionSchema = new mongoose.Schema(
  {
    userId: { type: mongoose.Schema.Types.ObjectId, ref: "User" },
    type: { type: String, enum: ["skin", "hair"] },

    answers: Object,

    predictedCondition: String,

    analysisDetails: Object, // 🔥 NEW (stores weighted scoring result)

    recommendedProducts: [
      { type: mongoose.Schema.Types.ObjectId, ref: "Product" },
    ],

    imageUrl: String,
  },
  { timestamps: true },
);

module.exports = mongoose.model("Submission", submissionSchema);
