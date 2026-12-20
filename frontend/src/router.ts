import { createRouter, createWebHistory } from 'vue-router'

import jobbyRoutes from './routes'

const router = createRouter({
  history: createWebHistory(),
  routes: [{ path: '/', redirect: '/jobby' }, ...jobbyRoutes],
})

export default router
