const API_BASE = import.meta.env.VITE_API_URL || '';

function getSessionToken() {
  try {
    const raw = localStorage.getItem('skillswap_session');
    if (!raw) return null;
    return JSON.parse(raw)?.token || null;
  } catch {
    return null;
  }
}

async function request(path, options = {}) {
  const token = getSessionToken();
  const res = await fetch(`${API_BASE}${path}`, {
    headers: {
      ...(options.body instanceof FormData ? {} : { 'Content-Type': 'application/json' }),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    },
    ...options,
  });

  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      detail = data.detail || detail;
    } catch {
      // ignore json parse error
    }
    throw new Error(detail);
  }
  return res.json();
}

export const api = {
  health: () => request('/api/health'),

  // Mobile + Demo OTP (1234) Auth
  sendOtp: (phone) =>
    request('/api/auth/send-otp', {
      method: 'POST',
      body: JSON.stringify({ phone }),
    }),
  verifyOtp: (payload) =>
    request('/api/auth/verify-otp', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  getMe: () => request('/api/auth/me'),
  logout: () => request('/api/auth/logout', { method: 'POST' }),

  // Sprints & Audits
  listSprints: (status) =>
    request(status && status !== 'all' ? `/api/sprints?status=${encodeURIComponent(status)}` : '/api/sprints'),
  getSprint: (id) => request(`/api/sprints/${id}`),
  createAudit: (payload) =>
    request('/api/audit', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  claimSprint: (id, squadMembers) =>
    request(`/api/sprints/${id}/claim`, {
      method: 'POST',
      body: JSON.stringify({ squad_members: squadMembers }),
    }),
  toggleChecklist: (id, itemId, done) =>
    request(`/api/sprints/${id}/checklist`, {
      method: 'POST',
      body: JSON.stringify({ item_id: itemId, done }),
    }),
  completeSprint: (id, payloadOrNote) =>
    request(`/api/sprints/${id}/complete`, {
      method: 'POST',
      body: JSON.stringify(
        typeof payloadOrNote === 'string'
          ? { proof_note: payloadOrNote }
          : payloadOrNote || {}
      ),
    }),
  verifySprint: (id, payload) =>
    request(`/api/sprints/${id}/verify`, {
      method: 'POST',
      body: JSON.stringify(payload || { approved: true }),
    }),

  // Storefronts & Squads
  getStorefront: (slug) => request(`/api/shops/${encodeURIComponent(slug)}`),
  updateStorefront: (slug, payload) =>
    request(`/api/shops/${encodeURIComponent(slug)}`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
    }),
  trackOrderClick: (slug) =>
    request(`/api/shops/${encodeURIComponent(slug)}/track-order`, {
      method: 'POST',
    }),
  listSquads: () => request('/api/squads'),

  // Profiles, Media & IG Posts
  listProfiles: (role) =>
    request(role ? `/api/profiles?role=${encodeURIComponent(role)}` : '/api/profiles'),
  getProfile: (handle, viewerHandle) =>
    request(
      `/api/profiles/${encodeURIComponent(handle)}${
        viewerHandle ? `?viewer_handle=${encodeURIComponent(viewerHandle)}` : ''
      }`
    ),
  loginOrRegister: (payload) =>
    request('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  uploadMedia: (fileOrBlob, filename) => {
    const fd = new FormData();
    fd.append('file', fileOrBlob, filename || fileOrBlob.name || 'media.bin');
    return request('/api/media/upload', {
      method: 'POST',
      body: fd,
    });
  },
  listPosts: ({
    postType,
    authorHandle,
    category,
    viewerHandle,
    sprintStatus,
    savedOnly,
    myProjectsOnly,
  } = {}) => {
    const params = new URLSearchParams();
    if (postType) params.set('post_type', postType);
    if (authorHandle) params.set('author_handle', authorHandle);
    if (category && category !== 'All') params.set('category', category);
    if (viewerHandle) params.set('viewer_handle', viewerHandle);
    if (sprintStatus) params.set('sprint_status', sprintStatus);
    if (savedOnly) params.set('saved_only', 'true');
    if (myProjectsOnly) params.set('my_projects_only', 'true');
    const qs = params.toString();
    return request(`/api/posts${qs ? `?${qs}` : ''}`);
  },
  listSavedPosts: (userHandle) =>
    request(`/api/posts/saved?user_handle=${encodeURIComponent(userHandle)}`),
  toggleSavePost: (postId, userHandle) =>
    request(`/api/posts/${postId}/save`, {
      method: 'POST',
      body: JSON.stringify({ user_handle: userHandle }),
    }),
  createVendorPost: (payload) =>
    request('/api/posts/vendor-request', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  createStudentSystemPost: (payload) =>
    request('/api/posts/student-system', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  likePost: (postId) => request(`/api/posts/${postId}/like`, { method: 'POST' }),
  addComment: (postId, payload) =>
    request(`/api/posts/${postId}/comments`, {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  adoptSystem: (postId, payload) =>
    request(`/api/posts/${postId}/adopt`, {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  // Show Interest, 1-on-1 DMs & Negotiation
  showInterest: (postId, userHandle, message) =>
    request('/api/interests', {
      method: 'POST',
      body: JSON.stringify({ post_id: postId, user_handle: userHandle, message }),
    }),
  listDMThreads: (userHandle) =>
    request(`/api/dm/threads?user_handle=${encodeURIComponent(userHandle)}`),
  createDMThread: (postId, userHandle, initialMessage) =>
    request('/api/dm/threads', {
      method: 'POST',
      body: JSON.stringify({
        post_id: postId,
        user_handle: userHandle,
        initial_message: initialMessage,
      }),
    }),
  getDMMessages: (threadId) => request(`/api/dm/threads/${threadId}/messages`),
  sendDMMessage: (threadId, senderHandle, body) =>
    request(`/api/dm/threads/${threadId}/messages`, {
      method: 'POST',
      body: JSON.stringify({ sender_handle: senderHandle, body }),
    }),

  // Offers & Modifications
  proposeOffer: (payload) =>
    request('/api/offers/propose', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  respondOffer: (offerId, payload) =>
    request(`/api/offers/${offerId}/respond`, {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  // AI Legal Agreements & Digital Signatures
  generateAgreement: (payload) =>
    request('/api/agreements/generate', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  getAgreement: (id) => request(`/api/agreements/${id}`),
  signAgreement: (id, payload) =>
    request(`/api/agreements/${id}/sign`, {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  // Active & Completed Projects
  createProject: (agreementId) =>
    request('/api/projects', {
      method: 'POST',
      body: JSON.stringify({ agreement_id: agreementId }),
    }),
  listProjects: ({ userHandle, status } = {}) => {
    const params = new URLSearchParams();
    if (userHandle) params.set('user_handle', userHandle);
    if (status) params.set('status', status);
    const qs = params.toString();
    return request(`/api/projects${qs ? `?${qs}` : ''}`);
  },
  getProject: (id) => request(`/api/projects/${id}`),
  toggleProjectChecklist: (id, itemId, done) =>
    request(`/api/projects/${id}/checklist`, {
      method: 'POST',
      body: JSON.stringify({ item_id: itemId, done }),
    }),
  completeProject: (id, payload) =>
    request(`/api/projects/${id}/complete`, {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
};
