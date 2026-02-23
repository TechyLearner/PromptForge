/**
 * API client — centralized HTTP communication with the Flask backend.
 *
 * - Base URL is auto-detected (uses Vite proxy in dev)
 * - All responses are unwrapped or throw structured errors
 * - Consistent error format for UI consumption
 */

const BASE_URL = '/api';

class ApiError extends Error {
    constructor(message, status, errors = {}) {
        super(message);
        this.name = 'ApiError';
        this.status = status;
        this.errors = errors;
    }
}

async function request(endpoint, options = {}) {
    const url = `${BASE_URL}${endpoint}`;
    const config = {
        headers: { 'Content-Type': 'application/json' },
        ...options,
    };

    if (config.body && typeof config.body === 'object') {
        config.body = JSON.stringify(config.body);
    }

    const response = await fetch(url, config);

    // Handle no-content responses (DELETE)
    if (response.status === 204) {
        return null;
    }

    const data = await response.json();

    if (!response.ok) {
        throw new ApiError(
            data.message || 'An error occurred',
            response.status,
            data.errors || {},
        );
    }

    return data;
}

// --- Prompts API ---
export const promptsApi = {
    list: (params = {}) => {
        const query = new URLSearchParams();
        if (params.search) query.set('search', params.search);
        if (params.collection_id) query.set('collection_id', params.collection_id);
        if (params.tag_id) query.set('tag_id', params.tag_id);
        const qs = query.toString();
        return request(`/prompts${qs ? `?${qs}` : ''}`);
    },
    get: (id) => request(`/prompts/${id}`),
    create: (data) => request('/prompts', { method: 'POST', body: data }),
    update: (id, data) => request(`/prompts/${id}`, { method: 'PUT', body: data }),
    delete: (id) => request(`/prompts/${id}`, { method: 'DELETE' }),
    getVersions: (id) => request(`/prompts/${id}/versions`),
    render: (id, variables) => request(`/prompts/${id}/render`, { method: 'POST', body: { variables } }),
    stats: () => request('/prompts/stats'),
};

// --- Collections API ---
export const collectionsApi = {
    list: () => request('/collections'),
    get: (id) => request(`/collections/${id}`),
    create: (data) => request('/collections', { method: 'POST', body: data }),
    update: (id, data) => request(`/collections/${id}`, { method: 'PUT', body: data }),
    delete: (id) => request(`/collections/${id}`, { method: 'DELETE' }),
};

// --- Tags API ---
export const tagsApi = {
    list: () => request('/tags'),
    create: (data) => request('/tags', { method: 'POST', body: data }),
    delete: (id) => request(`/tags/${id}`, { method: 'DELETE' }),
};

export { ApiError };
