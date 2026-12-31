const API_BASE = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '');

const TOKEN_KEY = 'krishi_doctor_token';
const GUEST_KEY = 'krishi_doctor_guest_id';

export function getStoredToken() {
  try {
    return localStorage.getItem(TOKEN_KEY) || '';
  } catch {
    return '';
  }
}

export function setStoredToken(token) {
  try {
    if (token) localStorage.setItem(TOKEN_KEY, token);
    else localStorage.removeItem(TOKEN_KEY);
  } catch {
    // ignore storage errors
  }
}

export function getGuestId() {
  try {
    let gid = localStorage.getItem(GUEST_KEY);
    if (!gid) {
      gid = `g-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
      localStorage.setItem(GUEST_KEY, gid);
    }
    return gid;
  } catch {
    return '';
  }
}

export function resolveMediaUrl(path) {
  if (!path) return '';
  if (path.startsWith('http')) return path;
  return `${API_BASE}${path}`;
}

async function request(path, options = {}) {
  const token = getStoredToken();
  const guestId = getGuestId();
  const headers = { ...(options.headers || {}) };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }
  if (guestId) {
    headers['X-Guest-Id'] = guestId;
  }
  if (!(options.body instanceof FormData) && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json';
  }

  let res;
  try {
    res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  } catch (netErr) {
    // One automatic retry helps when the cloud server is waking from idle sleep
    if ((options.method || 'GET').toUpperCase() === 'GET' || path.startsWith('/api/auth/')) {
      await new Promise((r) => setTimeout(r, 2500));
      try {
        res = await fetch(`${API_BASE}${path}`, { ...options, headers });
      } catch {
        const err = new Error('Could not connect to server. Please check your internet and try again in a few seconds.');
        err.cause = netErr;
        throw err;
      }
    } else {
      const err = new Error('Could not connect to server. Please check your internet and try again in a few seconds.');
      err.cause = netErr;
      throw err;
    }
  }

  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    const isRevoked = res.headers.get('X-Session-Revoked') === 'true';
    try {
      const data = await res.json();
      if (data?.detail) {
        message = typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail);
      }
    } catch {
      // fallback
    }
    if (
      (res.status === 401 && getStoredToken() && !path.startsWith('/api/auth/login')) ||
      (res.status === 403 && isRevoked)
    ) {
      setStoredToken('');
      if (typeof window !== 'undefined') {
        window.dispatchEvent(new CustomEvent('krishi:session-invalidated', { detail: { message } }));
      }
    }
    const err = new Error(message);
    err.status = res.status;
    throw err;
  }

  return res.json();
}

export const api = {
  health: () => request('/api/health'),
  languages: () => request('/api/languages'),
  diseases: (lang) => request(`/api/diseases?lang=${encodeURIComponent(lang)}`),

  register: (payload) =>
    request('/api/auth/register', { method: 'POST', body: JSON.stringify(payload) }),
  login: (payload) =>
    request('/api/auth/login', { method: 'POST', body: JSON.stringify(payload) }),
  googleAuth: (credential, preferred_language) =>
    request('/api/auth/google', {
      method: 'POST',
      body: JSON.stringify({ credential, preferred_language }),
    }),
  me: () => request('/api/auth/me'),
  updateProfile: (payload) =>
    request('/api/auth/profile', { method: 'PUT', body: JSON.stringify(payload) }),

  weather: ({ location, lat, lon }) => {
    const params = new URLSearchParams();
    if (location) params.set('location', location);
    if (lat != null) params.set('lat', String(lat));
    if (lon != null) params.set('lon', String(lon));
    return request(`/api/weather?${params.toString()}`);
  },

  scanLeaf: (formData) =>
    request('/api/scan', { method: 'POST', body: formData }),
  listScans: ({ lang = 'hi', savedOnly = false, statusFilter = '', crop = '', disease = '', search = '' } = {}) => {
    const params = new URLSearchParams({ lang });
    if (savedOnly) params.set('saved_only', 'true');
    if (statusFilter) params.set('status_filter', statusFilter);
    if (crop) params.set('crop', crop);
    if (disease) params.set('disease', disease);
    if (search) params.set('search', search);
    return request(`/api/scans?${params.toString()}`);
  },
  compareScans: (a, b, lang = 'hi') =>
    request(`/api/scans/compare?a=${encodeURIComponent(a)}&b=${encodeURIComponent(b)}&lang=${encodeURIComponent(lang)}`),
  getScan: (id, lang) =>
    request(`/api/scans/${id}${lang ? `?lang=${encodeURIComponent(lang)}` : ''}`),
  toggleSaveScan: (id, is_saved) =>
    request(`/api/scans/${id}/save`, { method: 'PATCH', body: JSON.stringify({ is_saved }) }),
  deleteScan: (id) =>
    request(`/api/scans/${id}`, { method: 'DELETE' }),
  pdfDownloadUrl: (id) => {
    const gid = getGuestId();
    return `${API_BASE}/api/scans/${id}/pdf${gid ? `?guest_id=${encodeURIComponent(gid)}` : ''}`;
  },
  downloadPdfAuthenticated: async (id) => {
    const token = getStoredToken();
    const gid = getGuestId();
    const headers = {};
    if (token) headers.Authorization = `Bearer ${token}`;
    if (gid) headers['X-Guest-Id'] = gid;
    const res = await fetch(`${API_BASE}/api/scans/${id}/pdf`, { headers });
    if (!res.ok) throw new Error('Could not download PDF report.');
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `krishi-doctor-report-${id}.pdf`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  },

  dashboardStats: (lang = 'hi') =>
    request(`/api/dashboard/stats?lang=${encodeURIComponent(lang)}`),

  chat: (payload) =>
    request('/api/chat', { method: 'POST', body: JSON.stringify(payload) }),
  chatHistory: (sessionId) =>
    request(`/api/chat/history?session_id=${encodeURIComponent(sessionId)}`),

  contact: (payload) =>
    request('/api/contact', { method: 'POST', body: JSON.stringify(payload) }),

  // Admin APIs (strict server-side RBAC)
  adminOverview: (lang = 'en') =>
    request(`/api/admin/overview?lang=${encodeURIComponent(lang)}`),
  adminUsers: (search = '') =>
    request(`/api/admin/users${search ? `?search=${encodeURIComponent(search)}` : ''}`),
  adminSetUserStatus: (userId, is_active) =>
    request(`/api/admin/users/${userId}/status`, {
      method: 'PATCH',
      body: JSON.stringify({ is_active }),
    }),
  adminScans: ({ lang = 'en', statusFilter = '' } = {}) => {
    const params = new URLSearchParams({ lang });
    if (statusFilter) params.set('status_filter', statusFilter);
    return request(`/api/admin/scans?${params.toString()}`);
  },
  adminDeleteScan: (scanId) =>
    request(`/api/admin/scans/${scanId}`, { method: 'DELETE' }),

  // Phase 3 APIs
  weatherForecast: ({ location, lat, lon, lang = 'hi' }) => {
    const params = new URLSearchParams({ lang });
    if (location) params.set('location', location);
    if (lat != null) params.set('lat', String(lat));
    if (lon != null) params.set('lon', String(lon));
    return request(`/api/weather/forecast?${params.toString()}`);
  },
  smartAdvisory: (payload) =>
    request('/api/advisory', { method: 'POST', body: JSON.stringify(payload) }),

  listCrops: () => request('/api/crops'),
  createCrop: (payload) =>
    request('/api/crops', { method: 'POST', body: JSON.stringify(payload) }),
  addCropLog: (cropId, formData) =>
    request(`/api/crops/${cropId}/logs`, { method: 'POST', body: formData }),
  deleteCrop: (cropId) =>
    request(`/api/crops/${cropId}`, { method: 'DELETE' }),

  analyzeSoil: (payload) =>
    request('/api/soil/analyze', { method: 'POST', body: JSON.stringify(payload) }),
  listSoilReports: () => request('/api/soil/reports'),
  deleteSoilReport: (id) =>
    request(`/api/soil/reports/${id}`, { method: 'DELETE' }),

  listSchemes: (lang = 'hi') =>
    request(`/api/schemes?lang=${encodeURIComponent(lang)}`),

  listNotifications: () => request('/api/notifications'),
  syncNotifications: (lang = 'hi') =>
    request(`/api/notifications/sync?lang=${encodeURIComponent(lang)}`, { method: 'POST' }),
  markNotificationRead: (id) =>
    request(`/api/notifications/${id}/read`, { method: 'PATCH' }),
  getNotifPrefs: () => request('/api/notifications/preferences'),
  updateNotifPrefs: (payload) =>
    request('/api/notifications/preferences', { method: 'PUT', body: JSON.stringify(payload) }),

  listCommunityPosts: ({ cropTag = '', category = '', search = '' } = {}) => {
    const params = new URLSearchParams();
    if (cropTag) params.set('crop_tag', cropTag);
    if (category) params.set('category', category);
    if (search) params.set('search', search);
    const qs = params.toString();
    return request(`/api/community/posts${qs ? `?${qs}` : ''}`);
  },
  createCommunityPost: (formData) =>
    request('/api/community/posts', { method: 'POST', body: formData }),
  addCommunityReply: (postId, payload) =>
    request(`/api/community/posts/${postId}/replies`, { method: 'POST', body: JSON.stringify(payload) }),
  likeCommunityPost: (postId) =>
    request(`/api/community/posts/${postId}/like`, { method: 'POST' }),
  likeCommunityReply: (replyId) =>
    request(`/api/community/replies/${replyId}/like`, { method: 'POST' }),
  reportCommunityPost: (postId) =>
    request(`/api/community/posts/${postId}/report`, { method: 'POST' }),

  adminAnalytics: ({ startDate = '', endDate = '', lang = 'en' } = {}) => {
    const params = new URLSearchParams({ lang });
    if (startDate) params.set('start_date', startDate);
    if (endDate) params.set('end_date', endDate);
    return request(`/api/admin/analytics?${params.toString()}`);
  },
  exportAdminCsv: async ({ startDate = '', endDate = '' } = {}) => {
    const token = getStoredToken();
    const params = new URLSearchParams();
    if (startDate) params.set('start_date', startDate);
    if (endDate) params.set('end_date', endDate);
    const res = await fetch(`${API_BASE}/api/admin/analytics/export?${params.toString()}`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    });
    if (!res.ok) throw new Error('CSV export failed.');
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'krishi-doctor-analytics.csv';
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  },
  moderatePost: (postId, status) =>
    request(`/api/admin/community/posts/${postId}/moderate`, {
      method: 'PATCH',
      body: JSON.stringify({ status }),
    }),

  // Phase 4 Android FCM Device Registration & Admin Session Revocation
  registerDeviceToken: (token, platform = 'android', language = 'hi') =>
    request('/api/devices/register', {
      method: 'POST',
      body: JSON.stringify({ token, platform, language }),
    }),
  unregisterDeviceToken: (token) =>
    request(`/api/devices/unregister?token=${encodeURIComponent(token)}`, { method: 'DELETE' }),
  adminRevokeSessions: (userId) =>
    request(`/api/admin/users/${userId}/revoke-sessions`, { method: 'POST' }),

  // Phase 6 Ecosystem APIs
  saveCommunityPost: (postId) =>
    request(`/api/community/posts/${postId}/save`, { method: 'POST' }),
  nestedReply: (postId, payload) =>
    request(`/api/community/posts/${postId}/nested-reply`, { method: 'POST', body: JSON.stringify(payload) }),

  listExperts: () => request('/api/experts'),
  applyExpert: (payload) =>
    request('/api/experts/apply', { method: 'POST', body: JSON.stringify(payload) }),
  submitConsultation: (formData) =>
    request('/api/consultations', { method: 'POST', body: formData }),
  listConsultations: () => request('/api/consultations'),
  adminListExperts: () => request('/api/admin/experts'),
  adminAddExpert: (payload) =>
    request('/api/admin/experts', { method: 'POST', body: JSON.stringify(payload) }),
  adminVerifyExpert: (expertId, verified) =>
    request(`/api/admin/experts/${expertId}/verify?verified=${verified}`, { method: 'PATCH' }),
  adminRespondConsultation: (cid, expert_response) =>
    request(`/api/admin/consultations/${cid}/respond`, { method: 'POST', body: JSON.stringify({ expert_response }) }),
  adminBroadcastNotif: (payload) =>
    request('/api/admin/notifications/broadcast', { method: 'POST', body: JSON.stringify(payload) }),

  listFarms: () => request('/api/farms'),
  createFarm: (payload) =>
    request('/api/farms', { method: 'POST', body: JSON.stringify(payload) }),
  addFarmField: (farmId, payload) =>
    request(`/api/farms/${farmId}/fields`, { method: 'POST', body: JSON.stringify(payload) }),
  addFarmExpense: (farmId, payload) =>
    request(`/api/farms/${farmId}/expenses`, { method: 'POST', body: JSON.stringify(payload) }),
  deleteFarm: (farmId) =>
    request(`/api/farms/${farmId}`, { method: 'DELETE' }),

  listKnowledge: ({ lang = 'hi', category = '', search = '' } = {}) => {
    const params = new URLSearchParams({ lang });
    if (category) params.set('category', category);
    if (search) params.set('search', search);
    return request(`/api/knowledge?${params.toString()}`);
  },
  toggleSaveArticle: (id) =>
    request(`/api/knowledge/${id}/save`, { method: 'POST' }),

  farmPlanCalc: (payload) =>
    request('/api/tools/plan', { method: 'POST', body: JSON.stringify(payload) }),
  cropCalendar: (lang = 'hi') =>
    request(`/api/tools/crop-calendar?lang=${encodeURIComponent(lang)}`),

  deleteMyAccount: (payload) =>
    request('/api/auth/account', { method: 'DELETE', body: JSON.stringify(payload) }),

  // Live Agricultural Expert Network & WebSocket URL helper
  wsUrl: (path) => {
    const token = getStoredToken();
    const explicit = (import.meta.env.VITE_WS_BASE_URL || '').replace(/\/$/, '');
    const apiBase = API_BASE;
    let origin;
    if (explicit) {
      origin = explicit;
    } else if (apiBase) {
      origin = apiBase.replace(/^http/, 'ws');
    } else {
      const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
      origin = `${proto}//${window.location.host}`;
    }
    const sep = path.includes('?') ? '&' : '?';
    return `${origin}${path}${token ? `${sep}token=${encodeURIComponent(token)}` : ''}`;
  },

  expertRegister: (formData) =>
    request('/api/experts/register', { method: 'POST', body: formData }),
  expertLogin: (payload) =>
    request('/api/auth/expert-login', { method: 'POST', body: JSON.stringify(payload) }),
  expertMe: () => request('/api/experts/me'),
  expertSetAvailability: (status) =>
    request('/api/experts/availability', { method: 'POST', body: JSON.stringify({ status }) }),
  expertHeartbeat: () => request('/api/experts/heartbeat', { method: 'POST' }),
  expertNetwork: ({ specialization = '', availability = '', language = '' } = {}) => {
    const params = new URLSearchParams();
    if (specialization) params.set('specialization', specialization);
    if (availability) params.set('availability', availability);
    if (language) params.set('language', language);
    const qs = params.toString();
    return request(`/api/experts/network${qs ? `?${qs}` : ''}`);
  },
  toggleSaveExpert: (expertId) =>
    request(`/api/experts/${expertId}/save`, { method: 'POST' }),

  createLiveConsultation: (formData) =>
    request('/api/live-consultations', { method: 'POST', body: formData }),
  listLiveConsultations: (statusFilter = '') =>
    request(`/api/live-consultations${statusFilter ? `?status_filter=${encodeURIComponent(statusFilter)}` : ''}`),
  getLiveConsultation: (id) => request(`/api/live-consultations/${id}`),
  acceptConsultation: (id) => request(`/api/live-consultations/${id}/accept`, { method: 'POST' }),
  rejectConsultation: (id) => request(`/api/live-consultations/${id}/reject`, { method: 'POST' }),
  cancelConsultation: (id) => request(`/api/live-consultations/${id}/cancel`, { method: 'POST' }),
  completeConsultation: (id) => request(`/api/live-consultations/${id}/complete`, { method: 'POST' }),
  submitConsultationFeedback: (id, payload) =>
    request(`/api/live-consultations/${id}/feedback`, { method: 'POST', body: JSON.stringify(payload) }),
  listConsultationMessages: (id) => request(`/api/live-consultations/${id}/messages`),
  sendConsultationMessage: (id, formData) =>
    request(`/api/live-consultations/${id}/messages`, { method: 'POST', body: formData }),
  markConsultationSeen: (id) => request(`/api/live-consultations/${id}/seen`, { method: 'POST' }),
  reportConsultation: (id, payload) =>
    request(`/api/live-consultations/${id}/report`, { method: 'POST', body: JSON.stringify(payload) }),

  // Government Krishi Sahayata Kendra
  govtServices: (lang = 'hi') => request(`/api/govt-center/services?lang=${encodeURIComponent(lang)}`),
  govtHelplines: ({ level = '', state = '', search = '' } = {}) => {
    const params = new URLSearchParams();
    if (level) params.set('level', level);
    if (state) params.set('state', state);
    if (search) params.set('search', search);
    const qs = params.toString();
    return request(`/api/govt-center/helplines${qs ? `?${qs}` : ''}`);
  },
  adminAddHelpline: (payload) =>
    request('/api/admin/govt-center/helplines', { method: 'POST', body: JSON.stringify(payload) }),
  adminDeleteHelpline: (hid) =>
    request(`/api/admin/govt-center/helplines/${hid}`, { method: 'DELETE' }),

  // Admin Verification & Real-Time Monitoring
  adminExpertApplications: () => request('/api/admin/experts/applications'),
  adminReviewExpert: (expertId, payload) =>
    request(`/api/admin/experts/${expertId}/review`, { method: 'PATCH', body: JSON.stringify(payload) }),
  adminExpertLogs: (expertId) => request(`/api/admin/experts/${expertId}/verification-logs`),
  adminChatReports: () => request('/api/admin/chat-reports'),
  adminUpdateChatReport: (reportId, status) =>
    request(`/api/admin/chat-reports/${reportId}?status=${encodeURIComponent(status)}`, { method: 'PATCH' }),
  adminRealtimeStatus: () => request('/api/admin/realtime/status'),

  // Paid Consultation, Profile/Fee, Earnings & Admin Commissions/Payments
  paymentConfig: () => request('/api/payments/config'),
  expertUpdateProfile: (payload) =>
    request('/api/experts/me/profile', { method: 'PUT', body: JSON.stringify(payload) }),
  expertEarnings: () => request('/api/experts/me/earnings'),
  bookPaidConsultation: (formData) =>
    request('/api/consultations/book', { method: 'POST', body: formData }),
  verifyConsultationPayment: (id, payload) =>
    request(`/api/consultations/${id}/verify-payment`, { method: 'POST', body: JSON.stringify(payload) }),
  failConsultationPayment: (id, payload) =>
    request(`/api/consultations/${id}/payment-failed`, { method: 'POST', body: JSON.stringify(payload) }),
  adminGetCommissions: () => request('/api/admin/commissions'),
  adminUpdateCommissions: (payload) =>
    request('/api/admin/commissions', { method: 'PUT', body: JSON.stringify(payload) }),
  adminListPayments: () => request('/api/admin/payments'),
  adminRefundConsultation: (cid, action = 'refund_pending') =>
    request(`/api/consultations/${cid}/refund?action=${encodeURIComponent(action)}`, { method: 'POST' }),

  // Live APMC Mandi Rates & Auto-Updated Govt Schemes Feed
  mandiFilters: () => request('/api/mandi/filters'),
  mandiRates: ({ state = '', district = '', commodity = '', search = '', limit = 50, refresh = false } = {}) => {
    const params = new URLSearchParams();
    if (state) params.set('state', state);
    if (district) params.set('district', district);
    if (commodity) params.set('commodity', commodity);
    if (search) params.set('search', search);
    params.set('limit', String(limit));
    if (refresh) params.set('refresh', 'true');
    return request(`/api/mandi/rates?${params.toString()}`);
  },
  govtSchemeUpdates: ({ lang = 'hi', limit = 18, refresh = false } = {}) =>
    request(`/api/govt-center/updates?lang=${encodeURIComponent(lang)}&limit=${limit}${refresh ? '&refresh=true' : ''}`),

  // Nearby Seed & Fertilizer Stores (OpenStreetMap live)
  nearbyStores: ({ location = '', lat = null, lon = null, radiusKm = 15 } = {}) => {
    const params = new URLSearchParams();
    if (location) params.set('location', location);
    if (lat != null && lon != null) {
      params.set('lat', String(lat));
      params.set('lon', String(lon));
    }
    params.set('radius_km', String(radiusKm));
    return request(`/api/nearby-stores?${params.toString()}`);
  },

  // Global AI Crop Intelligence & Model Transparency (Wave 0)
  globalCrops: ({ category = '', status = '', search = '' } = {}) => {
    const params = new URLSearchParams();
    if (category) params.set('category', category);
    if (status) params.set('status', status);
    if (search) params.set('search', search);
    const qs = params.toString();
    return request(`/api/catalog/crops${qs ? `?${qs}` : ''}`);
  },
  cropDiseases: (cropKey = '') =>
    request(`/api/catalog/diseases${cropKey ? `?crop_key=${encodeURIComponent(cropKey)}` : ''}`),
  modelTransparency: () => request('/api/transparency/models'),
  cropRegistry: ({ diseaseStatus = '', category = '', priorityOnly = false, pilotOnly = false, search = '' } = {}) => {
    const params = new URLSearchParams();
    if (diseaseStatus) params.set('disease_status', diseaseStatus);
    if (category) params.set('category', category);
    if (priorityOnly) params.set('priority_only', 'true');
    if (pilotOnly) params.set('pilot_only', 'true');
    if (search) params.set('search', search);
    const qs = params.toString();
    return request(`/api/registry/crops${qs ? `?${qs}` : ''}`);
  },
  cropRegistryDetail: (cropKey) => request(`/api/registry/crops/${encodeURIComponent(cropKey)}`),

  // Wave 2 (Fruits/Veg) & Wave 3 (Pest Intelligence & Scanner)
  fruitsCatalog: () => request('/api/catalog/fruits'),
  vegetablesCatalog: () => request('/api/catalog/vegetables'),
  pestModelStatus: () => request('/api/pests/model-status'),
  pestCatalog: ({ cropKey = '', status = '', pestGroup = '', search = '' } = {}) => {
    const params = new URLSearchParams();
    if (cropKey) params.set('crop_key', cropKey);
    if (status) params.set('status', status);
    if (pestGroup) params.set('pest_group', pestGroup);
    if (search) params.set('search', search);
    const qs = params.toString();
    return request(`/api/pests/catalog${qs ? `?${qs}` : ''}`);
  },
  scanPest: (formData) => request('/api/pests/scan', { method: 'POST', body: formData }),
  listPestScans: () => request('/api/pests/scans'),

  // Wave 4 (Nutrients), Wave 5 (Grounded RAG Assistant), & Unified Global AI Scanner
  nutrientCatalog: ({ groupType = '', search = '' } = {}) => {
    const params = new URLSearchParams();
    if (groupType) params.set('group_type', groupType);
    if (search) params.set('search', search);
    const qs = params.toString();
    return request(`/api/nutrients/catalog${qs ? `?${qs}` : ''}`);
  },
  scanNutrient: (formData) => request('/api/nutrients/scan', { method: 'POST', body: formData }),
  listNutrientScans: () => request('/api/nutrients/scans'),
  ragChat: (payload) => request('/api/assistant/rag', { method: 'POST', body: JSON.stringify(payload) }),
  unifiedScan: (formData) => request('/api/scan/unified', { method: 'POST', body: formData }),
  wave6aModelStatus: () => request('/api/wave6a/model-status'),
  wave6aScan: (formData) => request('/api/wave6a/scan', { method: 'POST', body: formData }),
  wave6bModelStatus: () => request('/api/wave6b/model-status'),
  wave6bScan: (formData) => request('/api/wave6b/scan', { method: 'POST', body: formData }),
  wave6cModelStatus: () => request('/api/wave6c/model-status'),
  wave6cScan: (formData) => request('/api/wave6c/scan', { method: 'POST', body: formData }),
  wave6dModelStatus: () => request('/api/wave6d/model-status'),
  wave6dScan: (formData) => request('/api/wave6d/scan', { method: 'POST', body: formData }),
  wave6eModelStatus: () => request('/api/wave6e/model-status'),
  wave6eScan: (formData) => request('/api/wave6e/scan', { method: 'POST', body: formData }),
  wave6fModelStatus: () => request('/api/wave6f/model-status'),
  wave6fScan: (formData) => request('/api/wave6f/scan', { method: 'POST', body: formData }),
  wave6gModelStatus: () => request('/api/wave6g/model-status'),
  wave6gScan: (formData) => request('/api/wave6g/scan', { method: 'POST', body: formData }),
  wave6hModelStatus: () => request('/api/wave6h/model-status'),
  wave6hScan: (formData) => request('/api/wave6h/scan', { method: 'POST', body: formData }),
  wave6iModelStatus: () => request('/api/wave6i/model-status'),
  wave6iScan: (formData) => request('/api/wave6i/scan', { method: 'POST', body: formData }),
  wave6jModelStatus: () => request('/api/wave6j/model-status'),
  wave6jScan: (formData) => request('/api/wave6j/scan', { method: 'POST', body: formData }),
  wave6kModelStatus: () => request('/api/wave6k/model-status'),
  wave6kScan: (formData) => request('/api/wave6k/scan', { method: 'POST', body: formData }),
  wave6lModelStatus: () => request('/api/wave6l/model-status'),
  wave6lScan: (formData) => request('/api/wave6l/scan', { method: 'POST', body: formData }),

  // Pan-India Startup Modules (Smart Spray Timing & Outbreak Alert Radar)
  sprayTiming: ({ location = '', state = '', lat = null, lon = null, lang = 'hi' } = {}) => {
    const params = new URLSearchParams({ lang });
    if (location) params.set('location', location);
    if (state) params.set('state', state);
    if (lat !== null && lon !== null) {
      params.set('lat', String(lat));
      params.set('lon', String(lon));
    }
    return request(`/api/spray-timing?${params.toString()}`);
  },
  outbreakRadar: ({ state = '', district = '', days = 14, lang = 'hi' } = {}) => {
    const params = new URLSearchParams({ days: String(days), lang });
    if (state) params.set('state', state);
    if (district) params.set('district', district);
    return request(`/api/outbreak-radar?${params.toString()}`);
  },
};
