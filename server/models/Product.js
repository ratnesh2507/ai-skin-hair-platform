const mongoose = require("mongoose");

const productSchema = new mongoose.Schema(
  {
    name: String,
    category: { type: String, enum: ["skin", "hair"] },
    conditionTags: [String],
    description: String,
    price: Number,
    imageUrl: String,
  },
  { timestamps: true },
);

module.exports = mongoose.model("Product", productSchema);
