import type { RouteRecordRaw } from 'vue-router'
import DefaultLayout from '@/layout/DefaultLayout.vue'

export const constantRoutes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '登录', public: true },
  },
]

export const asyncRoutes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'Root',
    component: DefaultLayout,
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: {
          title: '首页',
          icon: 'HomeFilled',
          roles: ['admin', 'doctor'],
        },
      },
      {
        path: 'patients',
        name: 'Patients',
        component: () => import('@/views/patient/PatientList.vue'),
        meta: {
          title: '患者管理',
          icon: 'UserFilled',
          roles: ['admin', 'doctor'],
          keepAlive: true,
        },
      },
      {
        path: 'doctor',
        name: 'DoctorManage',
        component: () => import('@/views/doctor/DoctorManage.vue'),
        meta: {
          title: '医生管理',
          icon: 'Avatar',
          roles: ['admin'],
          keepAlive: true,
        },
      },
      {
        path: 'user-manage',
        name: 'UserManage',
        component: () => import('@/views/system/UserManage.vue'),
        meta: {
          title: '用户管理',
          icon: 'Setting',
          roles: ['admin'],
        },
      },
      {
        path: 'system-log',
        name: 'SystemLog',
        component: () => import('@/views/system/SystemLog.vue'),
        meta: {
          title: '系统日志',
          icon: 'Document',
          roles: ['admin'],
        },
      },
    ],
  },
  {
    path: '/403',
    name: 'Forbidden',
    component: () => import('@/views/Forbidden.vue'),
    meta: { title: '无权限', public: true },
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFound.vue'),
    meta: { title: '页面不存在', public: true },
  },
]

export function filterRoutesByRole(routes: RouteRecordRaw[], role: string) {
  const res: RouteRecordRaw[] = []
  for (const route of routes) {
    const meta: any = route.meta || {}
    const roles: string[] | undefined = meta.roles
    const allowed = !roles || roles.includes(role)
    if (!allowed) continue
    const r: RouteRecordRaw = { ...route }
    if (r.children) {
      r.children = filterRoutesByRole(r.children, role)
    }
    res.push(r)
  }
  return res
}
