const express = require("express");
const multer = require("multer");
const { uploadDatasetController } = require("../controllers/datasetController");

const router = express.Router();
const upload = multer({
  storage: multer.memoryStorage(),
  limits: { fileSize: 20 * 1024 * 1024 },
});

router.post("/upload", upload.single("file"), uploadDatasetController);

module.exports = router;
