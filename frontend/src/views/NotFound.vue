<script setup lang="ts">
import { useRouter } from 'vue-router'

const router = useRouter()
</script>

<template>
  <el-result icon="info" title="页面不存在" sub-title="请检查访问地址是否正确">
    <template #extra>
      <el-button type="primary" @click="router.replace('/dashboard')">返回首页</el-button>
    </template>
  </el-result>
</template>

