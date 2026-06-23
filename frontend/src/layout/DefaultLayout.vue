<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  Avatar,
  Document,
  Expand,
  Fold,
  HomeFilled,
  Memo,
  Setting,
  Tickets,
  UserFilled,
  Wallet,
} from '@element-plus/icons-vue'
import { asyncRoutes, filterRoutesByRole } from '@/router/routes'
import { useUserStore } from '@/store/user'
import { logoutApi } from '@/api/auth'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const appTitle = (import.meta.env.VITE_APP_TITLE as string) || '医院患者病历综合管理系统'
const isCollapse = ref(false)

const iconMap: Record<string, any> = {
  HomeFilled,
  UserFilled,
  Setting,
  Document,
  Avatar,
  Memo,
  Tickets,
  Wallet,
}

const asideWidth = computed(() => (isCollapse.value ? '64px' : '220px'))

function getMenuRootChildren() {
  const root = asyncRoutes.find((item) => item.name === 'Root')
  return root?.children || []
}

const menuRoutes = computed(() => {
  const role = userStore.role
  const allowed = role ? filterRoutesByRole(getMenuRootChildren(), role) : []
  return allowed.filter((item) => !(item.meta as any)?.hidden)
})

const breadcrumbs = computed(() => {
  const defaultPath = userStore.role === 'doctor' ? '/profile' : '/dashboard'
  const defaultTitle = userStore.role === 'doctor' ? '个人中心' : '首页'
  const items = route.matched
    .filter((item) => (item.meta as any)?.title && item.path !== '/')
    .map((item) => ({ path: item.path, title: (item.meta as any).title as string }))
  if (!items.length) return [{ path: defaultPath, title: defaultTitle }]
  if (items[0].path === defaultPath) return items
  return [{ path: defaultPath, title: defaultTitle }, ...items]
})

const displayName = computed(() => userStore.user?.real_name || userStore.user?.username || '-')
const roleText = computed(() => (userStore.role === 'admin' ? '管理员' : '医生'))

async function onChangePassword() {
  await router.push('/profile#password-card')
}

async function onLogout() {
  try {
    await logoutApi()
  } catch {}
  userStore.logoutLocal()
  await router.replace('/login')
}
</script>

<template>
  <el-container class="layout">
    <el-aside class="layout__aside" :width="asideWidth">
      <div class="layout__aside-header">
        <span class="layout__app-title">{{ appTitle }}</span>
        <el-button class="layout__collapse-btn" link :icon="isCollapse ? Expand : Fold" @click="isCollapse = !isCollapse" />
      </div>

      <el-menu
        class="layout__menu"
        router
        :default-active="route.path"
        :collapse="isCollapse"
        :collapse-transition="false"
      >
        <el-menu-item v-for="item in menuRoutes" :key="String(item.name)" :index="`/${item.path}`.replace('//', '/')">
          <el-icon v-if="(item.meta as any)?.icon">
            <component :is="iconMap[(item.meta as any).icon as string]" />
          </el-icon>
          <span>{{ (item.meta as any)?.title }}</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="layout__header">
        <el-breadcrumb class="layout__breadcrumb" separator=">">
          <el-breadcrumb-item
            v-for="(item, index) in breadcrumbs"
            :key="item.path"
            :to="index < breadcrumbs.length - 1 ? { path: item.path } : undefined"
            :class="{ 'layout__breadcrumb-last': index === breadcrumbs.length - 1 }"
          >
            {{ item.title }}
          </el-breadcrumb-item>
        </el-breadcrumb>

        <el-dropdown trigger="hover">
          <span class="layout__user-trigger">
            <el-avatar :size="28" class="layout__avatar">{{ displayName.slice(0, 1).toUpperCase() }}</el-avatar>
            <span class="layout__username">{{ displayName }}</span>
            <el-tag size="small">{{ roleText }}</el-tag>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item @click="router.push('/profile')">个人中心</el-dropdown-item>
              <el-dropdown-item @click="onChangePassword">修改密码</el-dropdown-item>
              <el-dropdown-item divided @click="onLogout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </el-header>

      <el-main class="layout__main">
        <router-view v-slot="{ Component, route: currentRoute }">
          <keep-alive>
            <component :is="Component" v-if="(currentRoute.meta as any)?.keepAlive" :key="currentRoute.fullPath" />
          </keep-alive>
          <component :is="Component" v-if="!(currentRoute.meta as any)?.keepAlive" :key="currentRoute.fullPath" />
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<style scoped lang="scss">
.layout {
  height: 100%;
}

.layout__aside {
  background: var(--app-bg-card);
  border-right: 1px solid var(--app-border-color);
}

.layout__aside-header {
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  font-weight: 700;
}

.layout__app-title {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.layout__collapse-btn {
  color: var(--app-text-secondary);
}

.layout__menu {
  border-right: none;
}

.layout__header {
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  background: var(--app-bg-card);
  border-bottom: 1px solid var(--app-color-primary);
}

.layout__user-trigger {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  user-select: none;
}

.layout__username {
  color: var(--app-text-primary);
  font-weight: 600;
}

.layout__main {
  padding: 20px;
}

.layout__breadcrumb-last :deep(.el-breadcrumb__inner) {
  color: var(--app-text-secondary);
  cursor: default;
}
</style>
