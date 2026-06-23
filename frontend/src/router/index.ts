import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import { asyncRoutes, constantRoutes } from './routes'
import { useUserStore } from '@/store/user'

const router = createRouter({
  history: createWebHistory(),
  routes: [...constantRoutes, ...asyncRoutes] as RouteRecordRaw[],
})

router.beforeEach(async (to) => {
  const userStore = useUserStore()
  const isPublic = Boolean((to.meta as any)?.public)

  if (to.path === '/') {
    return { path: '/login' }
  }

  if (!isPublic && !userStore.token) {
    return { path: '/login', query: { redirect: to.fullPath } }
  }

  if (userStore.token && !userStore.role) {
    try {
      await userStore.fetchMe()
    } catch {
      userStore.logoutLocal()
      return { path: '/login', query: { redirect: to.fullPath } }
    }
  }

  if (to.path === '/login' && userStore.token) {
    return { path: userStore.role === 'doctor' ? '/profile' : '/dashboard' }
  }

  if (to.path === '/dashboard' && userStore.role === 'doctor') {
    return { path: '/profile' }
  }

  const roles = (to.meta as any)?.roles as string[] | undefined
  if (roles && userStore.role && !roles.includes(userStore.role)) {
    return '/403'
  }

  return true
})

export default router
