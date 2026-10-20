const axios = require("axios");
const FormData = require("form-data");

const PYTHON_API_URL = process.env.PYTHON_API_URL || "http://localhost:8000";

async function uploadDataset(file) {
  const form = new FormData();
  form.append("file", file.buffer, {
    filename: file.originalname,
    contentType: file.mimetype || "application/octet-stream",
  });

  const response = await axios.post(`${PYTHON_API_URL}/upload`, form, {
    headers: form.getHeaders(),
    maxBodyLength: 20 * 1024 * 1024,
    timeout: 120000,
  });

  return response.data;
}

module.exports = { uploadDataset };
