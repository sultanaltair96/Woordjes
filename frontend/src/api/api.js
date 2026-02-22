const API_URL = import.meta.env.VITE_API_URL || "/api";

const handleResponse = async (response) => {
  if (!response.ok) {
    if (response.status === 401) {
      localStorage.removeItem("token");
      window.location.href = "/login";
    }
    const error = await response.json().catch(() => ({ detail: "An error occurred" }));
    throw new Error(error.detail || "Request failed");
  }
  return response.json();
};

const getHeaders = () => {
  const token = localStorage.getItem("token");
  return {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };
};

export const api = {
  auth: {
    login: (username, password) =>
      fetch(`${API_URL}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
      }).then(handleResponse),
    register: (username, password) =>
      fetch(`${API_URL}/auth/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
      }).then(handleResponse),
  },
  cards: {
    study: (params = {}) =>
      fetch(`${API_URL}/cards/study`, {
        method: "POST",
        headers: getHeaders(),
        body: JSON.stringify(params),
      }).then(handleResponse),
    review: (wordId, quality) =>
      fetch(`${API_URL}/cards/review`, {
        method: "POST",
        headers: getHeaders(),
        body: JSON.stringify({ word_id: wordId, quality }),
      }).then(handleResponse),
    stats: () =>
      fetch(`${API_URL}/cards/stats`, {
        headers: getHeaders(),
      }).then(handleResponse),
    words: (params = {}) => {
      const query = new URLSearchParams(params).toString();
      return fetch(`${API_URL}/cards/words?${query}`, {
        headers: getHeaders(),
      }).then(handleResponse);
    },
  },
};
