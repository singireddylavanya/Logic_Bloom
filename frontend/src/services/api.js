const API_BASE = (import.meta.env.VITE_API_BASE_URL || '/api').replace(/\/$/, '');
const TOKEN_KEY = 'lb_auth_token';

export const authStorage = {
  getToken: () =>
    localStorage.getItem(TOKEN_KEY) || sessionStorage.getItem(TOKEN_KEY) || '',
  setToken: (token, rememberMe) => {
    localStorage.removeItem(TOKEN_KEY);
    sessionStorage.removeItem(TOKEN_KEY);
    if (rememberMe) {
      localStorage.setItem(TOKEN_KEY, token);
    } else {
      sessionStorage.setItem(TOKEN_KEY, token);
    }
  },
  clearToken: () => {
    localStorage.removeItem(TOKEN_KEY);
    sessionStorage.removeItem(TOKEN_KEY);
  },
};

async function request(path, options = {}) {
  const token = authStorage.getToken();
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {}),
  };

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  let data = null;
  const text = await res.text();
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = { detail: text };
    }
  }

  if (!res.ok) {
    if (res.status === 401 && !path.startsWith('/auth/login') && !path.startsWith('/auth/signup')) {
      authStorage.clearToken();
    }
    const err = new Error(
      (data && (data.detail?.message || data.detail || data.message)) ||
        `Request failed with status ${res.status}`
    );
    err.status = res.status;
    err.payload = data;
    throw err;
  }

  return data;
}

export const api = {
  // Authentication
  signup: (body) =>
    request('/auth/signup', { method: 'POST', body: JSON.stringify(body) }),
  login: (body) =>
    request('/auth/login', { method: 'POST', body: JSON.stringify(body) }),
  getMe: () => request('/auth/me'),
  logout: () => request('/auth/logout', { method: 'POST' }),
  forgotPassword: (identifier) =>
    request('/auth/forgot-password', {
      method: 'POST',
      body: JSON.stringify({ identifier }),
    }),
  resetPassword: (body) =>
    request('/auth/reset-password', { method: 'POST', body: JSON.stringify(body) }),

  getHealth: () => request('/health'),
  getProfile: () => request('/profile'),
  updateProfile: (body) =>
    request('/profile', { method: 'PUT', body: JSON.stringify(body) }),

  getTopics: () => request('/topics'),
  getTopic: (topicId) => request(`/topics/${encodeURIComponent(topicId)}`),
  getTopicLessons: (topicId) =>
    request(`/topics/${encodeURIComponent(topicId)}/lessons`),
  completeLesson: (lessonId, quizScore = null) =>
    request(`/lessons/${lessonId}/complete`, {
      method: 'POST',
      body: JSON.stringify({ quiz_score: quizScore }),
    }),

  getTopicProblems: (topicId, { difficulty = '', search = '' } = {}) => {
    const params = new URLSearchParams();
    if (difficulty && difficulty !== 'All') params.set('difficulty', difficulty);
    if (search && search.trim()) params.set('search', search.trim());
    const qs = params.toString();
    return request(
      `/topics/${encodeURIComponent(topicId)}/problems${qs ? `?${qs}` : ''}`
    );
  },

  getProblem: (problemId) =>
    request(`/problems/${encodeURIComponent(problemId)}`),

  getSandboxStatus: () => request('/sandbox/status'),
  executeCustom: (body) =>
    request('/execute', { method: 'POST', body: JSON.stringify(body) }),
  runTests: (body) =>
    request('/run-tests', { method: 'POST', body: JSON.stringify(body) }),
  submitProgram: (body) =>
    request('/submit', { method: 'POST', body: JSON.stringify(body) }),

  getSubmissions: ({ topicId = null, verdict = '', limit = 50 } = {}) => {
    const params = new URLSearchParams();
    if (topicId) params.set('topic_id', String(topicId));
    if (verdict && verdict !== 'All') params.set('verdict', verdict);
    params.set('limit', String(limit));
    return request(`/submissions?${params.toString()}`);
  },
  getProgress: () => request('/progress'),
  getResults: () => request('/results'),

  getAiStatus: () => request('/ai/status'),
  getAiHistory: (problemId) => request(`/ai/history/${problemId}`),
  resetAiHistory: (problemId) =>
    request(`/ai/reset/${problemId}`, { method: 'POST' }),
  callAiAction: (action, body) =>
    request(`/ai/${action}`, { method: 'POST', body: JSON.stringify(body) }),
};
