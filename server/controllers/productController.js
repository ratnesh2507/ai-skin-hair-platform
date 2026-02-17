const Product = require("../models/Product");

exports.createProduct = async (req, res) => {
  try {
    const { name, category } = req.body;

    if (!name || !category)
      return res.status(400).json({ message: "Missing required fields" });

    const product = await Product.create(req.body);

    res.status(201).json({
      message: "Product created",
      product,
    });
  } catch (err) {
    res.status(500).json({ message: err.message });
  }
};

// GET /api/products?conditionTag=oily_skin&category=skin
exports.getProducts = async (req, res) => {
  try {
    const { conditionTag, category } = req.query;

    const filter = {};
    if (conditionTag) filter.conditionTags = conditionTag;
    if (category) filter.category = category;

    const products = await Product.find(filter);
    res.json(products);
  } catch (err) {
    res.status(500).json({ message: err.message });
  }
};

exports.deleteProduct = async (req, res) => {
  try {
    const product = await Product.findById(req.params.id);

    if (!product) return res.status(404).json({ message: "Product not found" });

    await product.deleteOne();

    res.json({ message: "Product removed" });
  } catch (err) {
    res.status(500).json({ message: err.message });
  }
};
