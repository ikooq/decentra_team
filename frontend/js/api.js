// API configuration
const API_BASE_URL = 'http://127.0.0.1:8000/api/v1';

// API client class
class APIClient {
    constructor() {
        this.baseURL = API_BASE_URL;
    }

    // Get auth token from localStorage
    getAuthToken() {
        return localStorage.getItem('auth_token');
    }

    // Set auth token in localStorage
    setAuthToken(token) {
        localStorage.setItem('auth_token', token);
    }

    // Remove auth token from localStorage
    removeAuthToken() {
        localStorage.removeItem('auth_token');
    }

    // Check if user is authenticated
    isAuthenticated() {
        return !!this.getAuthToken();
    }

    // Make HTTP request
    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const token = this.getAuthToken();

        const config = {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers,
            },
            ...options,
        };

        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }

        try {
            const response = await fetch(url, config);

            // Handle 401 Unauthorized
            if (response.status === 401) {
                this.removeAuthToken();
                window.location.href = '/login.html';
                return;
            }

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
            }

            // Handle empty responses
            const contentType = response.headers.get('content-type');
            if (contentType && contentType.includes('application/json')) {
                return await response.json();
            }

            return response;
        } catch (error) {
            console.error('API request failed:', error);
            throw error;
        }
    }

    // GET request
    async get(endpoint, options = {}) {
        return this.request(endpoint, { ...options, method: 'GET' });
    }

    // POST request
    async post(endpoint, data = null, options = {}) {
        return this.request(endpoint, {
            ...options,
            method: 'POST',
            body: data ? JSON.stringify(data) : null,
        });
    }

    // PATCH request
    async patch(endpoint, data = null, options = {}) {
        return this.request(endpoint, {
            ...options,
            method: 'PATCH',
            body: data ? JSON.stringify(data) : null,
        });
    }

    // DELETE request
    async delete(endpoint, options = {}) {
        return this.request(endpoint, { ...options, method: 'DELETE' });
    }

    // Upload file
    async uploadFile(endpoint, formData, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const token = this.getAuthToken();

        const config = {
            method: 'POST',
            body: formData,
            headers: {
                ...options.headers,
            },
        };

        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }

        try {
            const response = await fetch(url, config);

            if (response.status === 401) {
                this.removeAuthToken();
                window.location.href = '/login.html';
                return;
            }

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
            }

            return await response.json();
        } catch (error) {
            console.error('File upload failed:', error);
            throw error;
        }
    }
}

// Create API client instance
const api = new APIClient();

// Auth API
export const authAPI = {
    async register(userData) {
        return api.post('/auth/register', userData);
    },

    async login(credentials) {
        const response = await api.post('/auth/login', credentials);
        if (response.access_token) {
            api.setAuthToken(response.access_token);
        }
        return response;
    },

    async getCurrentUser() {
        return api.get('/auth/me');
    },

    logout() {
        api.removeAuthToken();
        window.location.href = '/index.html';
    }
};

// Users API
export const usersAPI = {
    async getProfile() {
        return api.get('/users/me');
    },

    async updateProfile(userData) {
        return api.patch('/users/me', userData);
    }
};

// Teams API
export const teamsAPI = {
    async createTeam(teamData) {
        return api.post('/teams', teamData);
    },

    async getTeams(track = null, search = null) {
        const params = new URLSearchParams();
        if (track) params.append('track', track);
        if (search) params.append('search', search);

        const queryString = params.toString();
        return api.get(`/teams${queryString ? `?${queryString}` : ''}`);
    },

    async getTeam(teamId) {
        return api.get(`/teams/${teamId}`);
    },

    async joinTeam(teamId, inviteCode) {
        return api.post(`/teams/${teamId}/join`, { invite_code: inviteCode });
    },

    async leaveTeam(teamId) {
        return api.delete(`/teams/${teamId}/leave`);
    },

    async updateTeam(teamId, teamData) {
        return api.patch(`/teams/${teamId}`, teamData);
    }
};

// Submissions API
export const submissionsAPI = {
    async createSubmission(submissionData) {
        const formData = new FormData();

        Object.keys(submissionData).forEach(key => {
            if (submissionData[key] !== null && submissionData[key] !== undefined) {
                formData.append(key, submissionData[key]);
            }
        });

        return api.uploadFile('/submissions', formData);
    },

    async getSubmissions() {
        return api.get('/submissions');
    },

    async getSubmission(submissionId) {
        return api.get(`/submissions/${submissionId}`);
    },

    async updateSubmission(submissionId, submissionData) {
        const formData = new FormData();

        Object.keys(submissionData).forEach(key => {
            if (submissionData[key] !== null && submissionData[key] !== undefined) {
                formData.append(key, submissionData[key]);
            }
        });

        return api.uploadFile(`/submissions/${submissionId}`, formData, { method: 'PATCH' });
    },

    async submitSubmission(submissionId) {
        return api.post(`/submissions/${submissionId}/submit`);
    },

    async deleteSubmission(submissionId) {
        return api.delete(`/submissions/${submissionId}`);
    }
};

// Posts API
export const postsAPI = {
    async getPosts(limit = 10, offset = 0) {
        return api.get(`/posts?limit=${limit}&offset=${offset}`);
    },

    async getPost(slug) {
        return api.get(`/posts/${slug}`);
    }
};

// Schedule API
export const scheduleAPI = {
    async getEvents(track = null) {
        const params = new URLSearchParams();
        if (track) params.append('track', track);

        const queryString = params.toString();
        return api.get(`/schedule${queryString ? `?${queryString}` : ''}`);
    },

    async getEvent(eventId) {
        return api.get(`/schedule/${eventId}`);
    }
};

// Partners API
export const partnersAPI = {
    async getPartners(tier = null) {
        const params = new URLSearchParams();
        if (tier) params.append('tier', tier);

        const queryString = params.toString();
        return api.get(`/partners${queryString ? `?${queryString}` : ''}`);
    },

    async getPartner(partnerId) {
        return api.get(`/partners/${partnerId}`);
    }
};

// Admin API
export const adminAPI = {
    async getStats() {
        return api.get('/admin/stats');
    },

    async getSubmissions() {
        return api.get('/admin/submissions');
    },

    async updateSubmissionStatus(submissionId, status) {
        return api.patch(`/admin/submissions/${submissionId}/status`, { status });
    },

    async exportUsers() {
        return api.get('/admin/export/users');
    },

    async exportTeams() {
        return api.get('/admin/export/teams');
    },

    async exportSubmissions() {
        return api.get('/admin/export/submissions');
    }
};

export default api;

