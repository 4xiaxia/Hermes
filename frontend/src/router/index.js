import { createRouter, createWebHashHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: () => import('@/views/Dashboard.vue')
  },
  {
    path: '/services',
    name: 'Services',
    component: () => import('@/views/Services.vue')
  },
  {
    path: '/routes',
    name: 'Routes',
    component: () => import('@/views/Routes.vue')
  },
  {
    path: '/routes/edit',
    name: 'LocalConfig',
    component: () => import('@/views/LocalConfig.vue')
  },
  {
    path: '/metrics-view',
    name: 'Metrics',
    component: () => import('@/views/Metrics.vue')
  }
]

const router = createRouter({
  history: createWebHashHistory(),
  routes
})

export default router
