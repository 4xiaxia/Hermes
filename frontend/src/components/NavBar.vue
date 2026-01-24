<template>
  <nav class="navbar">
    <div class="nav-brand">
      <router-link to="/">
        <span class="logo">H</span>
        <span class="brand-text">Hermes</span>
      </router-link>
    </div>
    <ul class="nav-links">
      <li>
        <router-link to="/" :class="{ active: $route.path === '/' }">
          {{ $t('common.dashboard') }}
        </router-link>
      </li>
      <li>
        <router-link to="/services" :class="{ active: $route.path === '/services' }">
          {{ $t('common.services') }}
        </router-link>
      </li>
      <li>
        <router-link to="/routes" :class="{ active: $route.path === '/routes' }">
          {{ $t('common.routes') }}
        </router-link>
      </li>
      <li>
        <router-link to="/routes/edit" :class="{ active: $route.path === '/routes/edit' }">
          {{ $t('common.localConfig') }}
        </router-link>
      </li>
      <li>
        <router-link to="/metrics-view" :class="{ active: $route.path === '/metrics-view' }">
          {{ $t('common.metrics') }}
        </router-link>
      </li>
      <li v-if="debug">
        <a :href="docsUrl" target="_blank">{{ $t('common.apiDocs') }}</a>
      </li>
    </ul>
    <div class="nav-right">
      <div class="nav-status">
        <span class="status-dot healthy"></span>
        <span class="status-text">v{{ version }}</span>
      </div>
      <LanguageSwitcher />
    </div>
  </nav>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import LanguageSwitcher from './LanguageSwitcher.vue'

const version = ref('1.0.0')
const debug = ref(window.DEBUG || false)

const docsUrl = computed(() => {
  const basePath = window.BASE_PATH || ''
  return `${basePath}/docs`
})

onMounted(async () => {
  try {
    const response = await fetch('/health')
    if (response.ok) {
      const data = await response.json()
      version.value = data.version || '1.0.0'
    }
  } catch (e) {
    // ignore
  }
})
</script>

<style scoped>
.navbar {
  background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
  padding: 1rem 2rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.nav-brand a {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  text-decoration: none;
}

.logo {
  width: 36px;
  height: 36px;
  background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: bold;
  font-size: 1.25rem;
}

.brand-text {
  color: white;
  font-size: 1.5rem;
  font-weight: bold;
}

.nav-links {
  display: flex;
  list-style: none;
  gap: 1rem;
  margin: 0;
  padding: 0;
}

.nav-links a {
  color: rgba(255,255,255,0.85);
  text-decoration: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  transition: all 0.2s;
}

.nav-links a:hover,
.nav-links a.active {
  color: white;
  background: rgba(255,255,255,0.1);
}

.nav-right {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.nav-status {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.status-dot.healthy {
  background: #2ecc71;
}

.status-text {
  color: rgba(255,255,255,0.7);
  font-size: 0.875rem;
}

@media (max-width: 1024px) {
  .navbar {
    flex-direction: column;
    gap: 1rem;
  }

  .nav-links {
    flex-wrap: wrap;
    justify-content: center;
  }
}
</style>
