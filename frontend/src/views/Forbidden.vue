<script setup lang="ts">
import { useRouter } from 'vue-router'

const router = useRouter()
</script>

<template>
  <el-result icon="warning" title="无权限" sub-title="当前账号没有访问该页面的权限">
    <template #extra>
      <el-button type="primary" @click="router.replace('/dashboard')">返回首页</el-button>
    </template>
  </el-result>
</template>

