import axios from "axios";

const api = axios.create({
  baseURL: "http://localhost:8000", // رابط الباك إند
});

export default api;
