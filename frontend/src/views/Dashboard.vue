<template>
  <div class="dashboard">
    <h1>{{ $t('dashboard.title') }}</h1>

    <!-- 状态卡片 -->
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon uptime">⏱</div>
        <div class="stat-info">
          <span class="stat-value">{{ stats.uptime }}</span>
          <span class="stat-label">{{ $t('dashboard.uptime') }}</span>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon routes">🔗</div>
        <div class="stat-info">
          <span class="stat-value">{{ stats.route_count }}</span>
          <span class="stat-label">{{ $t('dashboard.routeCount') }}</span>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon requests">📈</div>
        <div class="stat-info">
          <span class="stat-value">{{ stats.total_requests }}</span>
          <span class="stat-label">{{ $t('dashboard.totalRequests') }}</span>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon success">✅</div>
        <div class="stat-info">
          <span class="stat-value">{{ stats.success_rate }}%</span>
          <span class="stat-label">{{ $t('dashboard.successRate') }}</span>
        </div>
      </div>
    </div>

    <!-- 性能指标 -->
    <div class="section">
      <h2>{{ $t('dashboard.performance') }}</h2>
      <div class="metrics-grid">
        <div class="metric-card">
          <span class="metric-label">{{ $t('dashboard.avgLatency') }}</span>
          <span class="metric-value">{{ stats.avg_latency_ms }} ms</span>
        </div>
        <div class="metric-card">
          <span class="metric-label">{{ $t('dashboard.p50Latency') }}</span>
          <span class="metric-value">{{ stats.p50_latency_ms }} ms</span>
        </div>
        <div class="metric-card">
          <span class="metric-label">{{ $t('dashboard.p95Latency') }}</span>
          <span class="metric-value">{{ stats.p95_latency_ms }} ms</span>
        </div>
        <div class="metric-card">
          <span class="metric-label">{{ $t('dashboard.p99Latency') }}</span>
          <span class="metric-value">{{ stats.p99_latency_ms }} ms</span>
        </div>
      </div>
    </div>

    <!-- 插件状态 -->
    <div class="section">
      <h2>{{ $t('dashboard.plugins') }}</h2>
      <div class="plugins-list">
        <div v-for="plugin in stats.plugins" :key="plugin.name" class="plugin-item">
          <span class="plugin-name">{{ plugin.name }}</span>
          <span class="plugin-priority">{{ $t('dashboard.priority') }}: {{ plugin.priority }}</span>
          <span :class="['plugin-status', plugin.enabled ? 'enabled' : 'disabled']">
            {{ plugin.enabled ? $t('common.enabled') : $t('common.disabled') }}
          </span>
        </div>
        <p v-if="!stats.plugins || stats.plugins.length === 0" class="empty-message">
          {{ $t('dashboard.noPlugins') }}
        </p>
      </div>
    </div>

    <!-- ServiceAtlas 连接状态 -->
    <div class="section">
      <h2>{{ $t('dashboard.registry') }}</h2>
      <div class="registry-info">
        <template v-if="stats.registry_enabled">
          <div :class="['registry-status', stats.registry_available ? 'connected' : 'disconnected']">
            <span class="status-icon">{{ stats.registry_available ? '✅' : '❌' }}</span>
            <span class="status-text">
              {{ stats.registry_available ? $t('common.connected') : $t('common.disconnected') }}
            </span>
          </div>
          <div class="registry-details">
            <p><strong>{{ $t('dashboard.registryAddress') }}：</strong>{{ stats.registry_url }}</p>
            <p><strong>{{ $t('dashboard.lastUpdate') }}：</strong>{{ stats.last_route_update }}</p>
          </div>
        </template>
        <template v-else>
          <div class="registry-status disconnected">
            <span class="status-icon">❌</span>
            <span class="status-text">{{ $t('common.notEnabled') }}</span>
          </div>
          <p class="registry-hint">{{ $t('dashboard.registryHint') }}</p>
        </template>
      </div>
    </div>

    <!-- 快捷操作 -->
    <div class="section">
      <h2>{{ $t('dashboard.quickActions') }}</h2>
      <div class="actions">
        <router-link to="/routes" class="btn btn-primary">{{ $t('dashboard.viewRoutes') }}</router-link>
        <router-link to="/metrics-view" class="btn btn-secondary">{{ $t('dashboard.viewMetrics') }}</router-link>
        <a href="/health" class="btn btn-outline" target="_blank">{{ $t('dashboard.healthCheck') }}</a>
        <a href="/metrics" class="btn btn-outline" target="_blank">{{ $t('dashboard.prometheusMetrics') }}</a>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { statsApi } from '@/api'

const stats = ref({
  uptime: '-',
  route_count: 0,
  total_requests: 0,
  success_rate: 0,
  avg_latency_ms: 0,
  p50_latency_ms: 0,
  p95_latency_ms: 0,
  p99_latency_ms: 0,
  plugins: [],
  registry_enabled: false,
  registry_available: false,
  registry_url: '',
  last_route_update: '-'
})

let refreshInterval = null

const loadStats = async () => {
  try {
    const data = await statsApi.getStats()
    stats.value = { ...stats.value, ...data }
  } catch (error) {
    console.error('Failed to load stats:', error)
  }
}

onMounted(() => {
  loadStats()
  refreshInterval = setInterval(loadStats, 10000)
})

onUnmounted(() => {
  if (refreshInterval) {
    clearInterval(refreshInterval)
  }
})
</script>

<style scoped>
.dashboard h1 {
  margin-bottom: 2rem;
  color: #2c3e50;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.stat-card {
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  display: flex;
  align-items: center;
  gap: 1rem;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}

.stat-icon {
  font-size: 2rem;
  width: 50px;
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
}

.stat-icon.uptime { background: #e8f4fd; }
.stat-icon.routes { background: #f3e8fd; }
.stat-icon.requests { background: #e8f8f0; }
.stat-icon.success { background: #fef3e8; }

.stat-info {
  display: flex;
  flex-direction: column;
}

.stat-value {
  font-size: 1.5rem;
  font-weight: bold;
  color: #2c3e50;
}

.stat-label {
  color: #7f8c8d;
  font-size: 0.875rem;
}

.section {
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  margin-bottom: 1.5rem;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}

.section h2 {
  color: #2c3e50;
  font-size: 1.25rem;
  margin-bottom: 1rem;
  padding-bottom: 0.5rem;
  border-bottom: 1px solid #ecf0f1;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 1rem;
}

.metric-card {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 1rem;
  text-align: center;
}

.metric-label {
  display: block;
  color: #7f8c8d;
  font-size: 0.875rem;
  margin-bottom: 0.5rem;
}

.metric-value {
  display: block;
  font-size: 1.25rem;
  font-weight: bold;
  color: #2c3e50;
}

.plugins-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.plugin-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 0.75rem;
  background: #f8f9fa;
  border-radius: 6px;
}

.plugin-name {
  font-weight: 500;
  flex: 1;
}

.plugin-priority {
  color: #7f8c8d;
  font-size: 0.875rem;
}

.plugin-status {
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 600;
}

.plugin-status.enabled {
  background: #d4edda;
  color: #155724;
}

.plugin-status.disabled {
  background: #f8d7da;
  color: #721c24;
}

.registry-info {
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 8px;
}

.registry-status {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.registry-status .status-icon {
  font-size: 1.25rem;
}

.registry-status .status-text {
  font-weight: 500;
}

.registry-status.connected .status-text {
  color: #155724;
}

.registry-status.disconnected .status-text {
  color: #721c24;
}

.registry-details p {
  margin: 0.5rem 0;
  color: #2c3e50;
}

.registry-hint {
  color: #7f8c8d;
  font-size: 0.875rem;
  margin: 0;
}

.actions {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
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

.btn-outline {
  background: transparent;
  border: 1px solid #bdc3c7;
  color: #2c3e50;
}

.btn:hover {
  opacity: 0.9;
  transform: translateY(-1px);
}

.empty-message {
  color: #7f8c8d;
  text-align: center;
  padding: 1rem;
}

@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }
}
</style>
