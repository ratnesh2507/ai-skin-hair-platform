const express = require("express");
const {
  submitQuestionnaire,
  submitImage,
} = require("../controllers/submissionController");

const upload = require("../middleware/uploadMiddleware");
const { protect } = require("../middleware/authMiddleware");

const router = express.Router();

router.post("/questionnaire", protect, submitQuestionnaire);
router.post("/image", protect, upload.single("image"), submitImage);

module.exports = router;
