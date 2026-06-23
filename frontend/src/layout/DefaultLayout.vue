<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Avatar, Document, Expand, Fold, HomeFilled, Setting, UserFilled } from '@element-plus/icons-vue'
import { asyncRoutes, filterRoutesByRole } from '@/router/routes'
import { useUserStore } from '@/store/user'
import { logoutApi } from '@/api/auth'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const appTitle = import.meta.env.VITE_APP_TITLE as string
const isCollapse = ref(false)

const iconMap: Record<string, any> = {
  HomeFilled,
  UserFilled,
  Setting,
  Document,
  Avatar,
}

const asideWidth = computed(() => (isCollapse.value ? '64px' : '220px'))

function getMenuRootChildren() {
  const root = asyncRoutes.find((r) => r.name === 'Root')
  return root?.children || []
}

const menuRoutes = computed(() => {
  const role = userStore.role
  const allowed = role ? filterRoutesByRole(getMenuRootChildren(), role) : []
  return allowed.filter((r) => !(r.meta as any)?.hidden)
})

const breadcrumbs = computed(() => {
  const items = route.matched
    .filter((m) => (m.meta as any)?.title && m.path !== '/')
    .map((m) => ({ path: m.path, title: (m.meta as any).title as string }))
  if (!items.length) return [{ path: '/dashboard', title: '首页' }]
  if (items[0].path === '/dashboard') return items
  return [{ path: '/dashboard', title: '首页' }, ...items]
})

const displayName = computed(() => userStore.user?.username || '-')

function onChangePassword() {
  ElMessage.info('演示功能：暂未接入修改密码接口')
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
        <el-menu-item v-for="r in menuRoutes" :key="String(r.name)" :index="`/${r.path}`.replace('//', '/')">
          <el-icon v-if="(r.meta as any)?.icon">
            <component :is="iconMap[(r.meta as any).icon as string]" />
          </el-icon>
          <span>{{ (r.meta as any)?.title }}</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="layout__header">
        <el-breadcrumb class="layout__breadcrumb" separator=">">
          <el-breadcrumb-item
            v-for="(b, idx) in breadcrumbs"
            :key="b.path"
            :to="idx < breadcrumbs.length - 1 ? { path: b.path } : undefined"
            :class="{ 'layout__breadcrumb-last': idx === breadcrumbs.length - 1 }"
          >
            {{ b.title }}
          </el-breadcrumb-item>
        </el-breadcrumb>

        <el-dropdown trigger="hover">
          <span class="layout__user-trigger">
            <el-avatar :size="28" class="layout__avatar">{{ displayName.slice(0, 1).toUpperCase() }}</el-avatar>
            <span class="layout__username">{{ displayName }}</span>
            <el-tag size="small">{{ userStore.role || '-' }}</el-tag>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item @click="onChangePassword">修改密码</el-dropdown-item>
              <el-dropdown-item divided @click="onLogout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </el-header>

      <el-main class="layout__main">
        <router-view v-slot="{ Component, route: r }">
          <keep-alive>
            <component :is="Component" v-if="(r.meta as any)?.keepAlive" :key="r.fullPath" />
          </keep-alive>
          <component :is="Component" v-if="!(r.meta as any)?.keepAlive" :key="r.fullPath" />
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
  height: $header-height;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 $padding-card;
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
  height: $header-height;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 $gap-module;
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
  padding: $gap-module;
}

.layout__breadcrumb-last :deep(.el-breadcrumb__inner) {
  color: var(--app-text-secondary);
  cursor: default;
}
</style>
