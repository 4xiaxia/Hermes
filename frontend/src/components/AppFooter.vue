<template>
  <footer class="footer">
    <p>{{ $t('footer.version', { version }) }}</p>
  </footer>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const version = ref('1.0.0')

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
.footer {
  background: #2c3e50;
  color: rgba(255,255,255,0.7);
  text-align: center;
  padding: 1rem;
  font-size: 0.875rem;
}

.footer p {
  margin: 0;
}
</style>
