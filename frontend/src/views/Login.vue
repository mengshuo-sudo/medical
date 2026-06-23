<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { defineRule, useField, useForm } from 'vee-validate'
import { required } from '@vee-validate/rules'
import { useUserStore } from '@/store/user'

defineRule('required', required)

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const appTitle = import.meta.env.VITE_APP_TITLE as string

const remember = ref(true)
const role = ref('auto')
const rememberKey = 'remember_login'
const remembered = computed(() => {
  const raw = localStorage.getItem(rememberKey)
  if (!raw) return null
  try {
    return JSON.parse(raw) as { username: string; password: string }
  } catch {
    return null
  }
})

const { handleSubmit, isSubmitting } = useForm({
  initialValues: {
    username: remembered.value?.username || 'admin',
    password: remembered.value?.password || 'admin123',
  },
})

const { value: username, errorMessage: usernameError } = useField<string>('username', 'required')
const { value: password, errorMessage: passwordError } = useField<string>('password', 'required')

const onSubmit = handleSubmit(async (values) => {
  await userStore.login(values)
  if (remember.value) {
    localStorage.setItem(rememberKey, JSON.stringify({ username: values.username, password: values.password }))
  } else {
    localStorage.removeItem(rememberKey)
  }
  ElMessage.success('登录成功')
  const redirect = (route.query.redirect as string) || '/dashboard'
  await router.replace(redirect)
})

const bgUrl =
  'https://coresg-normal.trae.ai/api/ide/v1/text_to_image?prompt=minimalistic%20hospital%20interior%2C%20clean%20white%20walls%2C%20soft%20light%2C%20light%20blue%20medical%20accents%2C%20modern%20reception%2C%20no%20text%2C%20professional%2C%20high%20detail&image_size=landscape_16_9'

function onForgotPassword() {
  ElMessage.info('演示功能：暂不支持找回密码')
}
</script>

<template>
  <div class="login">
    <div class="login__left" :style="{ backgroundImage: `url(${bgUrl})` }">
      <div class="login__left-mask">
        <div class="login__left-title">{{ appTitle }}</div>
        <div class="login__left-sub">简约专业 · 浅蓝医疗风 · 干净柔和</div>
      </div>
    </div>

    <div class="login__right">
      <el-card class="login__card">
        <template #header>
          <div class="login__card-header">{{ appTitle }}</div>
        </template>

        <el-form label-position="top" @submit.prevent="onSubmit">
          <el-form-item label="用户名" :error="usernameError">
            <el-input v-model="username" autocomplete="username" />
          </el-form-item>

          <el-form-item label="密码" :error="passwordError">
            <el-input v-model="password" type="password" show-password autocomplete="current-password" />
          </el-form-item>

          <el-form-item label="角色">
            <el-select v-model="role" placeholder="选择角色">
              <el-option label="自动识别" value="auto" />
              <el-option label="管理员" value="admin" />
              <el-option label="医生" value="doctor" />
            </el-select>
          </el-form-item>

          <div class="login__extras">
            <el-checkbox v-model="remember">记住账号密码</el-checkbox>
            <el-button link type="primary" @click="onForgotPassword">忘记密码</el-button>
          </div>

          <el-button class="login__submit" type="primary" :loading="isSubmitting" native-type="submit">
            登录
          </el-button>

          <div class="login__tip">默认管理员：admin / admin123</div>
        </el-form>
      </el-card>
    </div>
  </div>
</template>

<style scoped lang="scss">
.login {
  height: 100%;
  display: flex;
  background: var(--app-bg-page);
}

.login__left {
  flex: 1;
  min-width: 560px;
  background-size: cover;
  background-position: center;
  position: relative;
}

.login__left-mask {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 56px;
  background: linear-gradient(90deg, rgba(22, 119, 255, 0.22), rgba(22, 119, 255, 0.02));
}

.login__left-title {
  font-size: 28px;
  font-weight: 800;
  color: var(--app-text-primary);
  max-width: 520px;
}

.login__left-sub {
  margin-top: 12px;
  font-size: $font-size-subtitle;
  color: var(--app-text-secondary);
}

.login__right {
  width: 520px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: $gap-module;
}

.login__card {
  width: 420px;
  border-radius: $radius-card;
  box-shadow: $shadow-card;
}

.login__card-header {
  font-weight: 700;
  font-size: $font-size-subtitle;
}

.login__extras {
  margin: 6px 0 12px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.login__submit {
  width: 100%;
}

.login__tip {
  margin-top: 12px;
  color: var(--app-text-secondary);
  font-size: $font-size-tip;
}
</style>
