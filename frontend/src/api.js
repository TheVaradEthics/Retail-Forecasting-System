const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!response.ok) {
    let message = `Request failed with status ${response.status}`;
    try {
      const payload = await response.json();
      message = payload.detail || payload.message || JSON.stringify(payload);
    } catch {
      // ignore JSON parsing errors
    }
    throw new Error(message);
  }

  return response.json();
}

export const api = {
  getRoot: () => request("/", { method: "GET" }),
  getStatus: () => request("/pipeline-status", { method: "GET" }),
  generateData: () => request("/generate-data", { method: "POST", body: JSON.stringify({}) }),
  train: () => request("/train", { method: "POST", body: JSON.stringify({}) }),
  runFullPipeline: () => request("/run-full-pipeline", { method: "POST", body: JSON.stringify({}) }),
  forecast: (payload) => request("/forecast", { method: "POST", body: JSON.stringify(payload) }),
  replenishment: (payload) => request("/replenishment", { method: "POST", body: JSON.stringify(payload) }),
};

export { API_BASE_URL };
