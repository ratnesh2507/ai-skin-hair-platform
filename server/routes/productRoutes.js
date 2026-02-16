const express = require("express");
const {
  createProduct,
  getProducts,
  deleteProduct,
} = require("../controllers/productController");

const { protect, adminOnly } = require("../middleware/authMiddleware");

const router = express.Router();

router.post("/", protect, adminOnly, createProduct);
router.get("/", getProducts);
router.delete("/:id", protect, adminOnly, deleteProduct);

module.exports = router;
