<template>
  <div class="routes-page">
    <div class="page-header">
      <h1>{{ $t('routes.title') }}</h1>
      <div class="header-info">
        <span class="route-count">{{ $t('routes.totalCount', { count: routes.length }) }}</span>
        <span :class="['last-update', isStale ? 'stale' : '']">
          {{ $t('routes.lastUpdate') }}: {{ lastUpdate }}
          <span v-if="isStale">({{ $t('routes.maybeStale') }})</span>
        </span>
        <router-link to="/local-config" class="btn btn-secondary btn-sm">
          {{ $t('routes.editLocalConfig') }}
        </router-link>
      </div>
    </div>

    <div class="routes-table-wrapper" v-if="routes.length > 0">
      <table class="routes-table">
        <thead>
          <tr>
            <th>{{ $t('routes.path') }}</th>
            <th>{{ $t('routes.method') }}</th>
            <th>{{ $t('routes.target') }}</th>
            <th>{{ $t('routes.serviceUrl') }}</th>
            <th>{{ $t('routes.status') }}</th>
            <th>{{ $t('routes.priority') }}</th>
            <th>{{ $t('routes.source') }}</th>
            <th>{{ $t('routes.auth') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="route in routes" :key="route.id || route.path" :class="{ disabled: !route.enabled }">
            <td>
              <code class="path-pattern">{{ route.path_pattern || route.path }}</code>
              <br v-if="route.strip_prefix">
              <small v-if="route.strip_prefix" class="strip-info">
                {{ $t('routes.stripPath') }}: {{ route.strip_path || route.path_pattern || route.path }}
              </small>
            </td>
            <td>
              <span class="methods-badge">{{ route.methods || route.method || 'ALL' }}</span>
            </td>
            <td>
              <span class="service-name">{{ route.target_service_name || route.target_service || '-' }}</span>
              <br>
              <small class="service-id">{{ route.target_service_id || route.service_id || '-' }}</small>
            </td>
            <td>
              <a v-if="route.target_service_url" :href="route.target_service_url" target="_blank" class="service-url">
                {{ route.target_service_url }}
              </a>
              <span v-else>-</span>
            </td>
            <td>
              <span :class="['status-badge', `status-${route.target_service_status || 'unknown'}`]">
                {{ getStatusText(route.target_service_status) }}
              </span>
              <br v-if="!route.enabled">
              <span v-if="!route.enabled" class="route-disabled">{{ $t('routes.routeDisabled') }}</span>
            </td>
            <td class="priority">{{ route.priority || 0 }}</td>
            <td>
              <span :class="['source-badge', route.is_local || route.source === 'local' ? 'local' : 'remote']">
                {{ route.is_local || route.source === 'local' ? $t('routes.local') : $t('routes.remote') }}
              </span>
            </td>
            <td>
              <span :class="['auth-badge', route.require_auth ? 'required' : 'public']">
                {{ route.require_auth ? $t('routes.authRequired') : $t('routes.authPublic') }}
              </span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-else class="empty-state">
      <div class="empty-icon">🔗</div>
      <h3>{{ $t('routes.noRoutes') }}</h3>
      <p>{{ $t('routes.noRoutesHint') }}</p>
      <ul>
        <li>{{ $t('routes.hintServiceAtlas') }}</li>
        <li><router-link to="/local-config">{{ $t('routes.hintLocalConfig') }}</router-link></li>
      </ul>
    </div>

    <div class="section">
      <h2>{{ $t('routes.refreshTitle') }}</h2>
      <div class="refresh-info">
        <p>{{ $t('routes.refreshHint', { interval: refreshInterval }) }}</p>
        <button class="btn btn-primary" @click="loadRoutes">{{ $t('routes.refreshNow') }}</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { routesApi, statsApi } from '@/api'

const { t } = useI18n()

const routes = ref([])
const lastUpdate = ref('-')
const isStale = ref(false)
const refreshInterval = ref(30)

const getStatusText = (status) => {
  if (!status) return t('routes.statusUnknown')
  const map = {
    healthy: t('routes.statusHealthy'),
    unhealthy: t('routes.statusUnhealthy'),
    unknown: t('routes.statusUnknown')
  }
  return map[status] || status
}

const loadRoutes = async () => {
  try {
    const data = await routesApi.getAll()
    routes.value = data.routes || data || []
    lastUpdate.value = new Date().toLocaleString()
    isStale.value = false
  } catch (error) {
    console.error('Failed to load routes:', error)
    isStale.value = true
  }
}

onMounted(() => {
  loadRoutes()
})
</script>

<style scoped>
.routes-page .page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
  flex-wrap: wrap;
  gap: 1rem;
}

.routes-page h1 {
  color: #2c3e50;
  margin: 0;
}

.header-info {
  display: flex;
  align-items: center;
  gap: 1rem;
  flex-wrap: wrap;
}

.route-count {
  background: #e8f4fd;
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.875rem;
  color: #1a5276;
}

.last-update {
  font-size: 0.875rem;
  color: #7f8c8d;
}

.last-update.stale {
  color: #e74c3c;
}

.routes-table-wrapper {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
  overflow-x: auto;
  margin-bottom: 2rem;
}

.routes-table {
  width: 100%;
  border-collapse: collapse;
}

.routes-table th,
.routes-table td {
  padding: 1rem;
  text-align: left;
  border-bottom: 1px solid #ecf0f1;
}

.routes-table th {
  background: #f8f9fa;
  font-weight: 600;
  color: #7f8c8d;
  font-size: 0.875rem;
  text-transform: uppercase;
}

.routes-table tr:hover {
  background: #f8f9fa;
}

.routes-table tr.disabled {
  opacity: 0.6;
}

.path-pattern {
  background: #ecf0f1;
  padding: 0.2rem 0.5rem;
  border-radius: 4px;
  font-size: 0.875rem;
}

.strip-info {
  color: #7f8c8d;
  font-size: 0.75rem;
}

.methods-badge {
  display: inline-block;
  padding: 0.25rem 0.5rem;
  background: #3498db;
  color: white;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 600;
}

.service-name {
  font-weight: 500;
}

.service-id {
  color: #7f8c8d;
  font-size: 0.75rem;
}

.service-url {
  color: #667eea;
  text-decoration: none;
  font-size: 0.875rem;
}

.service-url:hover {
  text-decoration: underline;
}

.status-badge {
  display: inline-block;
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 600;
}

.status-healthy { background: #d4edda; color: #155724; }
.status-unhealthy { background: #f8d7da; color: #721c24; }
.status-unknown { background: #e2e3e5; color: #383d41; }

.route-disabled {
  color: #e74c3c;
  font-size: 0.75rem;
}

.priority {
  font-weight: 500;
  text-align: center;
}

.source-badge {
  display: inline-block;
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 600;
}

.source-badge.local { background: #d4edda; color: #155724; }
.source-badge.remote { background: #d4e6f1; color: #1a5276; }

.auth-badge {
  display: inline-block;
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 600;
}

.auth-badge.required { background: #ffeaa7; color: #856404; }
.auth-badge.public { background: #e8f8f0; color: #155724; }

.empty-state {
  background: white;
  border-radius: 12px;
  padding: 3rem;
  text-align: center;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
  margin-bottom: 2rem;
}

.empty-icon {
  font-size: 4rem;
  margin-bottom: 1rem;
}

.empty-state h3 {
  color: #2c3e50;
  margin-bottom: 0.5rem;
}

.empty-state p {
  color: #7f8c8d;
  margin-bottom: 1rem;
}

.empty-state ul {
  list-style: none;
  padding: 0;
}

.empty-state li {
  margin: 0.5rem 0;
  color: #7f8c8d;
}

.empty-state a {
  color: #667eea;
}

.section {
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}

.section h2 {
  color: #2c3e50;
  font-size: 1.25rem;
  margin-bottom: 1rem;
}

.refresh-info {
  display: flex;
  align-items: center;
  gap: 1rem;
  flex-wrap: wrap;
}

.refresh-info p {
  color: #7f8c8d;
  margin: 0;
}

.btn {
  display: inline-block;
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 1rem;
  text-decoration: none;
  transition: all 0.2s;
}

.btn-primary {
  background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
  color: white;
}

.btn-secondary {
  background: #ecf0f1;
  color: #2c3e50;
}

.btn-sm {
  padding: 0.4rem 0.8rem;
  font-size: 0.875rem;
}
</style>
