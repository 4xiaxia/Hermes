import { getBasePath } from '@/utils/basePath'

// 自动从 URL 推导网关前缀
const BASE_URL = getBasePath()

async function request(url, options = {}) {
  const response = await fetch(`${BASE_URL}${url}`, {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers
    },
    credentials: 'same-origin',
    ...options
  })

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: response.statusText }))
    throw new Error(error.detail || 'Request failed')
  }

  return response.json()
}

/**
 * 统计 API
 */
export const statsApi = {
  getStats: () => request('/api/stats'),
  getHealth: () => request('/health')
}

/**
 * 服务 API
 */
export const servicesApi = {
  getAll: async () => {
    const data = await request('/api/services')
    return data.services || []
  }
}

/**
 * 路由 API
 */
export const routesApi = {
  getAll: () => request('/api/routes'),
  create: (data) => request('/api/routes', {
    method: 'POST',
    body: JSON.stringify(data)
  }),
  update: (id, data) => request(`/api/routes/${id}`, {
    method: 'PUT',
    body: JSON.stringify(data)
  }),
  delete: (id) => request(`/api/routes/${id}`, {
    method: 'DELETE'
  })
}

/**
 * 本地配置 API
 */
export const configApi = {
  getLocalConfig: () => request('/api/routes/local'),
  saveLocalConfig: (content) => request('/api/routes/local', {
    method: 'PUT',
    body: JSON.stringify({ content })
  }),
  validateLocalConfig: (content) => request('/api/routes/local/validate', {
    method: 'POST',
    body: JSON.stringify({ content })
  })
}

/**
 * 指标 API
 */
export const metricsApi = {
  getMetrics: () => request('/api/metrics/summary')
}

/**
 * 插件 API
 */
export const pluginsApi = {
  getAll: () => request('/api/plugins')
}
