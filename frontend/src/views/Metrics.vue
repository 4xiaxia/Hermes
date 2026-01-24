<template>
  <div class="metrics-page">
    <div class="page-header">
      <h1>{{ $t('metrics.title') }}</h1>
      <button class="btn btn-secondary" @click="loadMetrics">
        {{ $t('common.refresh') }}
      </button>
    </div>

    <!-- 概览指标 -->
    <div class="section">
      <h2>{{ $t('metrics.requestOverview') }}</h2>
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-icon requests">📊</div>
          <div class="stat-info">
            <span class="stat-value">{{ stats.total_requests || 0 }}</span>
            <span class="stat-label">{{ $t('metrics.totalRequests') }}</span>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon success">✅</div>
          <div class="stat-info">
            <span class="stat-value">{{ stats.success_count || 0 }}</span>
            <span class="stat-label">{{ $t('metrics.successRequests') }}</span>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon errors">❌</div>
          <div class="stat-info">
            <span class="stat-value">{{ stats.total_errors || 0 }}</span>
            <span class="stat-label">{{ $t('metrics.errorRequests') }}</span>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon rate">📈</div>
          <div class="stat-info">
            <span class="stat-value">{{ stats.success_rate || 0 }}%</span>
            <span class="stat-label">{{ $t('metrics.successRate') }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 延迟指标 -->
    <div class="section">
      <h2>{{ $t('metrics.latencyDistribution') }}</h2>
      <div class="latency-grid">
        <div class="latency-card">
          <div class="latency-bar" :style="{ '--height': Math.min(stats.avg_latency_ms / 5, 100) + '%' }"></div>
          <span class="latency-value">{{ stats.avg_latency_ms || 0 }} ms</span>
          <span class="latency-label">{{ $t('metrics.avgLatency') }}</span>
        </div>
        <div class="latency-card">
          <div class="latency-bar" :style="{ '--height': Math.min(stats.p50_latency_ms / 5, 100) + '%' }"></div>
          <span class="latency-value">{{ stats.p50_latency_ms || 0 }} ms</span>
          <span class="latency-label">P50</span>
        </div>
        <div class="latency-card">
          <div class="latency-bar" :style="{ '--height': Math.min(stats.p95_latency_ms / 5, 100) + '%' }"></div>
          <span class="latency-value">{{ stats.p95_latency_ms || 0 }} ms</span>
          <span class="latency-label">P95</span>
        </div>
        <div class="latency-card">
          <div class="latency-bar" :style="{ '--height': Math.min(stats.p99_latency_ms / 5, 100) + '%' }"></div>
          <span class="latency-value">{{ stats.p99_latency_ms || 0 }} ms</span>
          <span class="latency-label">P99</span>
        </div>
      </div>
    </div>

    <!-- 状态码分布 -->
    <div class="section" v-if="Object.keys(stats.status_codes || {}).length > 0">
      <h2>{{ $t('metrics.statusCodeDistribution') }}</h2>
      <div class="status-codes">
        <div v-for="(count, code) in stats.status_codes" :key="code"
             :class="['status-code-item', `status-${Math.floor(code / 100)}xx`]">
          <span class="code">{{ code }}</span>
          <span class="count">{{ count }}</span>
        </div>
      </div>
    </div>

    <!-- 按路由统计 -->
    <div class="section">
      <h2>{{ $t('metrics.routeStats') }}</h2>
      <table class="metrics-table" v-if="routeStats.length > 0">
        <thead>
          <tr>
            <th>{{ $t('metrics.route') }}</th>
            <th>{{ $t('metrics.requests') }}</th>
            <th>{{ $t('metrics.errors') }}</th>
            <th>{{ $t('metrics.successRate') }}</th>
            <th>{{ $t('metrics.avgLatency') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in routeStats" :key="item.route">
            <td><code>{{ item.route }}</code></td>
            <td>{{ item.requests }}</td>
            <td :class="{ 'has-errors': item.errors > 0 }">{{ item.errors }}</td>
            <td>
              <span :class="['success-rate', { warning: item.success_rate < 90, danger: item.success_rate < 50 }]">
                {{ item.success_rate }}%
              </span>
            </td>
            <td>{{ item.avg_latency_ms }} ms</td>
          </tr>
        </tbody>
      </table>
      <p v-else class="empty-message">{{ $t('metrics.noRouteStats') }}</p>
    </div>

    <!-- 导出选项 -->
    <div class="section">
      <h2>{{ $t('metrics.exportTitle') }}</h2>
      <div class="actions">
        <a href="/metrics" class="btn btn-primary" target="_blank">{{ $t('metrics.prometheusFormat') }}</a>
        <a href="/metrics/summary" class="btn btn-secondary" target="_blank">{{ $t('metrics.jsonSummary') }}</a>
        <button class="btn btn-outline" @click="loadMetrics">{{ $t('metrics.refreshPage') }}</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { metricsApi } from '@/api'

const stats = ref({
  total_requests: 0,
  success_count: 0,
  total_errors: 0,
  success_rate: 0,
  avg_latency_ms: 0,
  p50_latency_ms: 0,
  p95_latency_ms: 0,
  p99_latency_ms: 0,
  status_codes: {}
})

const routeStats = ref([])
let refreshTimer = null

const loadMetrics = async () => {
  try {
    const data = await metricsApi.getMetrics()
    stats.value = {
      total_requests: data.total_requests || 0,
      success_count: data.success_count || 0,
      total_errors: data.total_errors || 0,
      success_rate: data.success_rate || 0,
      avg_latency_ms: data.avg_latency_ms || 0,
      p50_latency_ms: data.p50_latency_ms || 0,
      p95_latency_ms: data.p95_latency_ms || 0,
      p99_latency_ms: data.p99_latency_ms || 0,
      status_codes: data.status_codes || {}
    }
    routeStats.value = data.route_stats || []
  } catch (error) {
    console.error('Failed to load metrics:', error)
  }
}

onMounted(() => {
  loadMetrics()
  // 每 30 秒自动刷新
  refreshTimer = setInterval(loadMetrics, 30000)
})

onUnmounted(() => {
  if (refreshTimer) {
    clearInterval(refreshTimer)
  }
})
</script>

<style scoped>
.metrics-page .page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.metrics-page h1 {
  color: #2c3e50;
  margin: 0;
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

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1.5rem;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 8px;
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

.stat-icon.requests { background: #e8f4fd; }
.stat-icon.success { background: #e8f8f0; }
.stat-icon.errors { background: #fdeaea; }
.stat-icon.rate { background: #f3e8fd; }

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

.latency-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1rem;
}

.latency-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 8px;
  position: relative;
  min-height: 120px;
}

.latency-bar {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: var(--height, 0%);
  background: linear-gradient(180deg, #3498db 0%, #2980b9 100%);
  border-radius: 0 0 8px 8px;
  opacity: 0.2;
  transition: height 0.3s;
}

.latency-value {
  font-size: 1.25rem;
  font-weight: bold;
  color: #2c3e50;
  z-index: 1;
  margin-top: auto;
}

.latency-label {
  color: #7f8c8d;
  font-size: 0.875rem;
  z-index: 1;
}

.status-codes {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
}

.status-code-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 0.75rem 1.25rem;
  border-radius: 8px;
  min-width: 80px;
}

.status-code-item .code {
  font-weight: bold;
  font-size: 1.25rem;
}

.status-code-item .count {
  font-size: 0.875rem;
  opacity: 0.8;
}

.status-2xx { background: #d4edda; color: #155724; }
.status-3xx { background: #d4e6f1; color: #1a5276; }
.status-4xx { background: #ffeaa7; color: #856404; }
.status-5xx { background: #f8d7da; color: #721c24; }

.metrics-table {
  width: 100%;
  border-collapse: collapse;
}

.metrics-table th,
.metrics-table td {
  padding: 0.75rem 1rem;
  text-align: left;
  border-bottom: 1px solid #ecf0f1;
}

.metrics-table th {
  background: #f8f9fa;
  font-weight: 600;
  color: #7f8c8d;
  font-size: 0.875rem;
}

.metrics-table code {
  background: #ecf0f1;
  padding: 0.2rem 0.5rem;
  border-radius: 4px;
  font-size: 0.875rem;
}

.metrics-table .has-errors {
  color: #e74c3c;
  font-weight: 500;
}

.success-rate {
  font-weight: 500;
}

.success-rate.warning {
  color: #f39c12;
}

.success-rate.danger {
  color: #e74c3c;
}

.empty-message {
  color: #7f8c8d;
  text-align: center;
  padding: 2rem;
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
  border: 1px solid #dfe6e9;
  color: #2c3e50;
}

.btn-outline:hover {
  background: #f8f9fa;
}

@media (max-width: 768px) {
  .latency-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
