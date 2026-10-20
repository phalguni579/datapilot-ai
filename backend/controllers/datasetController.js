const { uploadDataset } = require("../services/datasetService");

async function uploadDatasetController(req, res) {
  if (!req.file) {
    return res.status(400).json({ status: "error", message: "Please select a CSV or Excel file." });
  }

  try {
    const result = await uploadDataset(req.file);
    return res.status(200).json(result);
  } catch (error) {
    console.error("Dataset processing failed:", error.response?.data || error.message);
    const upstreamStatus = error.response?.status;
    return res.status(upstreamStatus === 400 ? 400 : 502).json({
      status: "error",
      message: error.response?.data?.detail || error.response?.data?.message || "The AI engine could not process this file."
    });
  }
}

module.exports = { uploadDatasetController };
