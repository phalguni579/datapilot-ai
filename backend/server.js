const express = require("express");
const cors = require("cors");
require("dotenv").config();

const datasetRoutes = require("./routes/datasetRoutes");

const app = express();
app.use(cors());
app.use(express.json({ limit: "1mb" }));

app.get("/api/health", (_req, res) => {
  res.json({ status: "success", message: "DataPilot AI backend is running." });
});

app.use("/api/datasets", datasetRoutes);

app.use((err, _req, res, _next) => {
  console.error("Backend error:", err.message);
  const status = err.code === "LIMIT_FILE_SIZE" ? 413 : 500;
  res.status(status).json({
    status: "error",
    message: status === 413 ? "File exceeds the 20 MB upload limit." : "Backend request failed."
  });
});

const PORT = Number(process.env.PORT || 5000);
app.listen(PORT, () => console.log(`DataPilot backend listening on port ${PORT}`));
