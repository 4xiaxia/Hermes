<template>
  <div class="local-config-page">
    <div class="page-header">
      <h1>{{ $t('localConfig.title') }}</h1>
      <div class="header-actions">
        <button class="btn btn-secondary" @click="reloadConfig" :disabled="loading">
          {{ $t('localConfig.reload') }}
        </button>
        <button class="btn btn-secondary" @click="validateConfig" :disabled="loading">
          {{ $t('localConfig.validate') }}
        </button>
        <button class="btn btn-primary" @click="saveConfig" :disabled="saving">
          {{ saving ? $t('common.loading') : $t('common.save') }}
        </button>
      </div>
    </div>

    <p class="description">{{ $t('localConfig.description') }}</p>

    <!-- 路由统计 -->
    <div class="stats-grid">
      <div class="stat-item">
        <span class="stat-value">{{ stats.remote }}</span>
        <span class="stat-label">{{ $t('localConfig.remoteRoutes') }}</span>
      </div>
      <div class="stat-item">
        <span class="stat-value">{{ stats.local }}</span>
        <span class="stat-label">{{ $t('localConfig.localRoutes') }}</span>
      </div>
      <div class="stat-item">
        <span class="stat-value">{{ stats.total }}</span>
        <span class="stat-label">{{ $t('localConfig.totalRoutes') }}</span>
      </div>
      <div class="stat-item">
        <span :class="['stat-value', stats.registryAvailable ? 'healthy' : 'unhealthy']">
          {{ stats.registryAvailable ? $t('common.connected') : $t('common.disconnected') }}
        </span>
        <span class="stat-label">ServiceAtlas</span>
      </div>
    </div>

    <!-- 状态消息 -->
    <div v-if="statusMessage" :class="['status-message', statusType]">
      {{ statusMessage }}
    </div>

    <!-- 编辑器 -->
    <div class="editor-wrapper">
      <div class="editor-toolbar">
        <span class="toolbar-title">routes.yaml</span>
      </div>
      <textarea
        v-model="configContent"
        class="config-editor"
        spellcheck="false"
        placeholder="# routes.yaml"
        @keydown="handleTab"
      ></textarea>
    </div>

    <!-- 配置说明 -->
    <div class="config-help">
      <h3>{{ $t('localConfig.helpTitle') }}</h3>
      <div class="help-content">
        <h4>{{ $t('localConfig.routeFields') }}</h4>
        <table class="help-table">
          <tr>
            <td><code>path_pattern</code></td>
            <td>{{ $t('localConfig.helpPathPattern') }}</td>
          </tr>
          <tr>
            <td><code>target_url</code></td>
            <td>{{ $t('localConfig.helpTargetUrl') }}</td>
          </tr>
          <tr>
            <td><code>target_service_id</code></td>
            <td>{{ $t('localConfig.helpTargetServiceId') }}</td>
          </tr>
          <tr>
            <td><code>methods</code></td>
            <td>{{ $t('localConfig.helpMethods') }}</td>
          </tr>
          <tr>
            <td><code>priority</code></td>
            <td>{{ $t('localConfig.helpPriority') }}</td>
          </tr>
          <tr>
            <td><code>strip_prefix</code></td>
            <td>{{ $t('localConfig.helpStripPrefix') }}</td>
          </tr>
        </table>

        <h4>{{ $t('localConfig.exampleTitle') }}</h4>
        <pre class="code-example">routes:
  - path_pattern: "/auth/**"
    target_url: "http://localhost:8000"
    priority: 100
    strip_prefix: true
    strip_path: "/auth"

  - path_pattern: "/api/docs/**"
    target_service_id: "deckview"
    priority: 50</pre>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { configApi, routesApi } from '@/api'

const { t } = useI18n()

const configContent = ref('')
const saving = ref(false)
const loading = ref(false)
const statusMessage = ref('')
const statusType = ref('')

const stats = reactive({
  remote: 0,
  local: 0,
  total: 0,
  registryAvailable: false
})

const showStatus = (message, type) => {
  statusMessage.value = message
  statusType.value = type
  if (type === 'success') {
    setTimeout(() => {
      statusMessage.value = ''
    }, 3000)
  }
}

const loadConfig = async () => {
  loading.value = true
  try {
    const data = await configApi.getLocalConfig()
    configContent.value = data.content || ''
    // 更新统计
    stats.local = data.local_routes || 0
    stats.remote = data.remote_routes || 0
    stats.total = data.total_routes || 0
    stats.registryAvailable = data.registry_available || false
  } catch (error) {
    console.error('Failed to load config:', error)
    showStatus(t('localConfig.loadFailed'), 'error')
  } finally {
    loading.value = false
  }
}

const reloadConfig = async () => {
  if (!confirm(t('localConfig.reloadConfirm'))) return
  await loadConfig()
  showStatus(t('localConfig.reloadSuccess'), 'success')
}

const validateConfig = async () => {
  loading.value = true
  try {
    const data = await configApi.validateLocalConfig(configContent.value)
    if (data.valid) {
      showStatus(t('localConfig.validateSuccess', { count: data.route_count }), 'success')
    } else {
      showStatus(`${t('localConfig.validateFailed')}: ${data.error}`, 'error')
    }
  } catch (error) {
    showStatus(`${t('localConfig.validateFailed')}: ${error.message}`, 'error')
  } finally {
    loading.value = false
  }
}

const saveConfig = async () => {
  saving.value = true
  try {
    const data = await configApi.saveLocalConfig(configContent.value)
    showStatus(t('localConfig.saveSuccess', { count: data.local_routes || 0 }), 'success')
    // 更新统计
    stats.local = data.local_routes || 0
    stats.total = (stats.remote || 0) + (data.local_routes || 0)
  } catch (error) {
    showStatus(`${t('localConfig.saveFailed')}: ${error.message}`, 'error')
  } finally {
    saving.value = false
  }
}

// Tab 键支持
const handleTab = (e) => {
  if (e.key === 'Tab') {
    e.preventDefault()
    const textarea = e.target
    const start = textarea.selectionStart
    const end = textarea.selectionEnd
    configContent.value = configContent.value.substring(0, start) + '  ' + configContent.value.substring(end)
    // 需要在下一个 tick 设置光标位置
    setTimeout(() => {
      textarea.selectionStart = textarea.selectionEnd = start + 2
    }, 0)
  }
}

onMounted(() => {
  loadConfig()
})
</script>

<style scoped>
.local-config-page .page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  flex-wrap: wrap;
  gap: 1rem;
}

.local-config-page h1 {
  color: #2c3e50;
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 0.5rem;
}

.description {
  color: #7f8c8d;
  margin-bottom: 1.5rem;
}

/* 统计卡片 */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.stat-item {
  background: white;
  border-radius: 8px;
  padding: 1rem;
  text-align: center;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}

.stat-value {
  display: block;
  font-size: 1.5rem;
  font-weight: bold;
  color: #2c3e50;
}

.stat-value.healthy { color: #27ae60; }
.stat-value.unhealthy { color: #e74c3c; }

.stat-label {
  font-size: 0.875rem;
  color: #7f8c8d;
}

/* 状态消息 */
.status-message {
  padding: 0.75rem 1rem;
  border-radius: 6px;
  margin-bottom: 1rem;
}

.status-message.success {
  background: #d4edda;
  color: #155724;
}

.status-message.error {
  background: #f8d7da;
  color: #721c24;
}

.status-message.info {
  background: #d1ecf1;
  color: #0c5460;
}

/* 编辑器 */
.editor-wrapper {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
  overflow: hidden;
  margin-bottom: 1.5rem;
}

.editor-toolbar {
  background: #f8f9fa;
  padding: 0.75rem 1rem;
  border-bottom: 1px solid #ecf0f1;
}

.toolbar-title {
  font-weight: 600;
  color: #7f8c8d;
  font-size: 0.875rem;
}

.config-editor {
  width: 100%;
  min-height: 400px;
  padding: 1rem;
  border: none;
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  font-size: 14px;
  line-height: 1.6;
  resize: vertical;
  background: #2c3e50;
  color: #ecf0f1;
}

.config-editor:focus {
  outline: none;
}

/* 配置说明 */
.config-help {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
  padding: 1.5rem;
}

.config-help h3 {
  color: #2c3e50;
  margin: 0 0 1rem 0;
}

.config-help h4 {
  color: #7f8c8d;
  font-size: 0.875rem;
  margin: 1.5rem 0 0.75rem 0;
}

.config-help h4:first-child {
  margin-top: 0;
}

.help-table {
  width: 100%;
  border-collapse: collapse;
}

.help-table td {
  padding: 0.5rem;
  border-bottom: 1px solid #ecf0f1;
  font-size: 0.875rem;
}

.help-table td:first-child {
  width: 180px;
}

.help-table code {
  background: #ecf0f1;
  padding: 0.2rem 0.4rem;
  border-radius: 4px;
  font-size: 0.8rem;
}

.code-example {
  background: #2c3e50;
  color: #ecf0f1;
  padding: 1rem;
  border-radius: 6px;
  font-size: 0.8rem;
  overflow-x: auto;
}

/* 按钮 */
.btn {
  display: inline-block;
  padding: 0.6rem 1.2rem;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.9rem;
  text-decoration: none;
  transition: all 0.2s;
}

.btn-primary {
  background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
  color: white;
}

.btn-primary:hover:not(:disabled) {
  opacity: 0.9;
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-secondary {
  background: #ecf0f1;
  color: #2c3e50;
}

.btn-secondary:hover:not(:disabled) {
  background: #dfe6e9;
}

.btn-secondary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    align-items: flex-start;
  }

  .header-actions {
    width: 100%;
    justify-content: flex-end;
  }
}
</style>
