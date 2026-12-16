import { createRouter, createWebHistory } from 'vue-router'
import CWRUDiagnosis from '@/views/CWRUDiagnosis/index.vue'

const routes = [
  {
    path: '/',
    name: 'CWRUDiagnosis',
    component: CWRUDiagnosis,
    meta: { title: 'CWRU轴承故障智能诊断系统' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to) => {
  if (to.meta.title) document.title = to.meta.title as string
})

export default router
