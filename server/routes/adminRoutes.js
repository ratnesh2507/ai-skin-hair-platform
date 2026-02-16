const express = require("express");
const { getAnalytics } = require("../controllers/adminController");
const { protect, adminOnly } = require("../middleware/authMiddleware");

const router = express.Router();

router.get("/analytics", protect, adminOnly, getAnalytics);

module.exports = router;
