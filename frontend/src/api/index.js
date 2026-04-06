import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:5001/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      const refreshToken = localStorage.getItem('refresh_token');
      if (refreshToken) {
        try {
          const response = await axios.post(
            `${api.defaults.baseURL}/auth/refresh`,
            {},
            { headers: { Authorization: `Bearer ${refreshToken}` } }
          );
          const { access_token } = response.data;
          localStorage.setItem('access_token', access_token);
          originalRequest.headers.Authorization = `Bearer ${access_token}`;
          return api(originalRequest);
        } catch (refreshError) {
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
          window.location.href = '/login';
        }
      }
    }

    return Promise.reject(error);
  }
);

export const authApi = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  logout: () => api.post('/auth/logout'),
  me: () => api.get('/auth/me'),
  changePassword: (data) => api.post('/auth/password', data),
};

export const projectsApi = {
  list: () => api.get('/projects'),
  get: (id) => api.get(`/projects/${id}`),
  create: (data) => api.post('/projects', data),
  update: (id, data) => api.put(`/projects/${id}`, data),
  delete: (id) => api.delete(`/projects/${id}`),
  members: (id) => api.get(`/projects/${id}/members`),
  addMember: (id, data) => api.post(`/projects/${id}/members`, data),
  removeMember: (projectId, userId) => api.delete(`/projects/${projectId}/members/${userId}`),
};

export const modulesApi = {
  list: (projectId) => api.get('/modules', { params: { project_id: projectId } }),
  tree: (projectId) => api.get('/modules/tree', { params: { project_id: projectId } }),
  create: (data) => api.post('/modules', data),
  update: (id, data) => api.put(`/modules/${id}`, data),
  delete: (id) => api.delete(`/modules/${id}`),
};

export const casesApi = {
  list: (params) => api.get('/cases', { params }),
  get: (id) => api.get(`/cases/${id}`),
  create: (data) => api.post('/cases', data),
  update: (id, data) => api.put(`/cases/${id}`, data),
  delete: (id) => api.delete(`/cases/${id}`),
  bulkDelete: (caseIds) => api.post('/cases/batch-delete', { case_ids: caseIds }),
  clone: (id, data) => api.post(`/cases/${id}/clone`, data),
  export: (projectId, caseIds) => {
    const token = localStorage.getItem('access_token');
    const params = new URLSearchParams({ project_id: projectId });
    if (caseIds?.length) {
      caseIds.forEach(id => params.append('case_ids', id));
    }
    return fetch(`${api.defaults.baseURL}/cases/export?${params}`, {
      headers: { Authorization: `Bearer ${token}` },
    }).then(res => res.blob());
  },
  import: (formData) => api.post('/cases/import', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  }),
  template: (projectId) => {
    const token = localStorage.getItem('access_token');
    return fetch(`${api.defaults.baseURL}/cases/export-template?project_id=${projectId}`, {
      headers: { Authorization: `Bearer ${token}` },
    }).then(res => res.blob());
  },
};

export const suitesApi = {
  list: (projectId) => api.get('/suites', { params: { project_id: projectId } }),
  get: (id) => api.get(`/suites/${id}`),
  create: (data) => api.post('/suites', data),
  update: (id, data) => api.put(`/suites/${id}`, data),
  delete: (id) => api.delete(`/suites/${id}`),
};

export const executionsApi = {
  list: (caseId) => api.get('/executions', { params: { case_id: caseId } }),
  get: (id) => api.get(`/executions/${id}`),
  create: (data) => api.post('/executions', data),
  update: (id, data) => api.put(`/executions/${id}`, data),
  batch: (data) => api.post('/executions/batch', data),
  listSuiteExecutions: (projectId) => api.get('/executions/suite-executions', { params: { project_id: projectId } }),
  createSuiteExecution: (data) => api.post('/executions/suite-executions', data),
  getSuiteExecution: (id) => api.get(`/executions/suite-executions/${id}`),
};

export const reportsApi = {
  list: (projectId) => api.get('/reports', { params: { project_id: projectId } }),
  get: (id) => api.get(`/reports/${id}`),
  create: (data) => api.post('/reports', data),
  delete: (id) => api.delete(`/reports/${id}`),
  summary: () => api.get('/reports/summary'),
  trend: () => api.get('/reports/trend'),
};

export default api;
