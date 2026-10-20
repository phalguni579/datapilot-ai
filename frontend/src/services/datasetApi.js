import api from "./api";

export async function uploadDataset(file) {
  const formData = new FormData();
  formData.append("file", file);

  const response = await api.post("/datasets/upload", formData);
  return response.data;
}
