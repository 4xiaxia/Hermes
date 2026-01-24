<template>
  <div class="services-page">
    <div class="page-header">
      <h1>{{ $t('services.title') }}</h1>
      <p class="subtitle">{{ $t('services.subtitle') }}</p>
    </div>

    <div v-if="services.length === 0" class="empty-state">
      <p>{{ $t('services.noServices') }}</p>
    </div>

    <div v-else class="services-grid">
      <a
        v-for="service in services"
        :key="service.id"
        :href="service.gateway_path"
        class="service-card"
        :class="{ 'service-unhealthy': service.status !== 'healthy' }"
      >
        <div class="service-icon">
          <span class="icon">{{ getServiceIcon(service.icon) }}</span>
        </div>
        <div class="service-info">
          <h3 class="service-name">{{ service.name }}</h3>
          <p class="service-description">{{ service.description }}</p>
          <div class="service-meta">
            <span class="service-id">{{ service.id }}</span>
            <span :class="['status-badge', `status-${service.status}`]">
              {{ service.status === 'healthy' ? $t('services.healthy') : $t('services.unhealthy') }}
            </span>
          </div>
        </div>
      </a>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { servicesApi } from '@/api'

const services = ref([])

const getServiceIcon = (icon) => {
  const iconMap = {
    'shield': '🛡️',
    'cube': '📦',
    'map': '🗺️',
    'file': '📄',
    'cloud': '☁️',
    'database': '💾',
    'server': '🖥️',
    'network': '🌐'
  }
  return iconMap[icon] || '📦'
}

const loadServices = async () => {
  try {
    services.value = await servicesApi.getAll()
  } catch (error) {
    console.error('Failed to load services:', error)
  }
}

onMounted(() => {
  loadServices()
})
</script>

<style scoped>
.services-page {
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 2rem;
}

.page-header h1 {
  color: #2c3e50;
  margin: 0 0 0.5rem 0;
  font-size: 2rem;
}

.subtitle {
  color: #7f8c8d;
  margin: 0;
  font-size: 1rem;
}

.empty-state {
  text-align: center;
  padding: 4rem 2rem;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}

.empty-state p {
  color: #7f8c8d;
  font-size: 1.1rem;
}

.services-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 1.5rem;
}

.service-card {
  display: flex;
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
  transition: all 0.3s ease;
  text-decoration: none;
  color: inherit;
  border: 2px solid transparent;
}

.service-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 20px rgba(0,0,0,0.1);
  border-color: #3498db;
}

.service-card.service-unhealthy {
  opacity: 0.6;
  border-color: #e74c3c;
}

.service-card.service-unhealthy:hover {
  border-color: #c0392b;
}

.service-icon {
  flex-shrink: 0;
  width: 60px;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  margin-right: 1rem;
}

.service-icon .icon {
  font-size: 2rem;
}

.service-info {
  flex: 1;
  min-width: 0;
}

.service-name {
  margin: 0 0 0.5rem 0;
  font-size: 1.25rem;
  color: #2c3e50;
  font-weight: 600;
}

.service-description {
  margin: 0 0 1rem 0;
  color: #7f8c8d;
  font-size: 0.9rem;
  line-height: 1.4;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.service-meta {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.service-id {
  font-family: 'Monaco', 'Courier New', monospace;
  font-size: 0.75rem;
  color: #95a5a6;
  background: #ecf0f1;
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
}

.status-badge {
  display: inline-block;
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.7rem;
  font-weight: 600;
  text-transform: uppercase;
}

.status-healthy {
  background: #d4edda;
  color: #155724;
}

.status-unhealthy {
  background: #f8d7da;
  color: #721c24;
}
</style>
