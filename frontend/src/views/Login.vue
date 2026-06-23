<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { defineRule, useField, useForm } from 'vee-validate'
import { required } from '@vee-validate/rules'
import { registerApi } from '@/api/auth'
import { useUserStore } from '@/store/user'

defineRule('required', required)

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const appTitle = import.meta.env.VITE_APP_TITLE as string

const remember = ref(true)
const showRegister = ref(false)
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

const registerLoading = ref(false)
const registerForm = ref({
  username: '',
  password: '',
  real_name: '',
  phone: '',
})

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

async function onRegister() {
  if (!registerForm.value.username || !registerForm.value.password || !registerForm.value.real_name || !registerForm.value.phone) {
    ElMessage.warning('请填写完整注册信息')
    return
  }
  registerLoading.value = true
  try {
    await registerApi({
      ...registerForm.value,
      role: 'doctor',
    })
    ElMessage.success('注册成功，请使用新账号登录')
    showRegister.value = false
    username.value = registerForm.value.username
    password.value = registerForm.value.password
    registerForm.value = {
      username: '',
      password: '',
      real_name: '',
      phone: '',
    }
  } finally {
    registerLoading.value = false
  }
}

const bgUrl =
  'https://coresg-normal.trae.ai/api/ide/v1/text_to_image?prompt=minimalistic%20hospital%20interior%2C%20clean%20white%20walls%2C%20soft%20light%2C%20light%20blue%20medical%20accents%2C%20modern%20reception%2C%20no%20text%2C%20professional%2C%20high%20detail&image_size=landscape_16_9'

function onForgotPassword() {
  ElMessage.info('演示版本暂不支持找回密码，请联系管理员重置')
}
</script>

<template>
  <div class="login">
    <div class="login__left" :style="{ backgroundImage: `url(${bgUrl})` }">
      <div class="login__left-mask">
        <div class="login__left-title">{{ appTitle }}</div>
        <div class="login__left-sub">智慧医疗后台，覆盖患者病历、检查检验、账单与系统管理的一体化平台</div>
        <div class="login__left-points">
          <div class="login__point">统一分页与接口数据结构</div>
          <div class="login__point">角色权限控制与登录失效跳转</div>
          <div class="login__point">病历、检查、账单、日志全链路闭环</div>
        </div>
      </div>
    </div>

    <div class="login__right">
      <el-card class="login__card">
        <template #header>
          <div class="login__card-header">
            <span>{{ showRegister ? '医生注册' : appTitle }}</span>
            <el-button link type="primary" @click="showRegister = !showRegister">
              {{ showRegister ? '返回登录' : '注册账号' }}
            </el-button>
          </div>
        </template>

        <el-form v-if="!showRegister" label-position="top" @submit.prevent="onSubmit">
          <el-form-item label="用户名" :error="usernameError">
            <el-input v-model="username" autocomplete="username" />
          </el-form-item>

          <el-form-item label="密码" :error="passwordError">
            <el-input v-model="password" type="password" show-password autocomplete="current-password" />
          </el-form-item>

          <div class="login__extras">
            <el-checkbox v-model="remember">记住账号密码</el-checkbox>
            <el-button link type="primary" @click="onForgotPassword">忘记密码</el-button>
          </div>

          <el-button class="login__submit" type="primary" :loading="isSubmitting" native-type="submit">
            登录
          </el-button>

          <div class="login__tip"></div>
        </el-form>

        <el-form v-else label-position="top">
          <el-form-item label="用户名">
            <el-input v-model="registerForm.username" maxlength="50" />
          </el-form-item>
          <el-form-item label="真实姓名">
            <el-input v-model="registerForm.real_name" maxlength="50" />
          </el-form-item>
          <el-form-item label="手机号">
            <el-input v-model="registerForm.phone" maxlength="11" />
          </el-form-item>
          <el-form-item label="密码">
            <el-input v-model="registerForm.password" type="password" show-password maxlength="32" />
          </el-form-item>
          <el-alert
            type="info"
            :closable="false"
            title="公开注册仅开放医生账号；管理员账号请在系统内由管理员创建。"
            class="login__alert"
          />
          <el-button class="login__submit" type="primary" :loading="registerLoading" @click="onRegister">
            提交注册
          </el-button>
        </el-form>
      </el-card>
    </div>
  </div>
</template>

<style scoped lang="scss">
.login {
  height: 100%;
  display: flex;
  background:
    radial-gradient(circle at top left, rgba(22, 119, 255, 0.12), transparent 35%),
    linear-gradient(180deg, #f5fbff 0%, #eef6fb 100%);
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
  gap: 16px;
  padding: 56px;
  background: linear-gradient(90deg, rgba(12, 74, 110, 0.34), rgba(22, 119, 255, 0.04));
}

.login__left-title {
  font-size: 30px;
  font-weight: 800;
  color: #ffffff;
  max-width: 560px;
  line-height: 1.35;
}

.login__left-sub {
  max-width: 520px;
  font-size: $font-size-subtitle;
  color: rgba(255, 255, 255, 0.88);
}

.login__left-points {
  display: grid;
  gap: 10px;
  margin-top: 8px;
}

.login__point {
  width: fit-content;
  padding: 8px 14px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.16);
  color: #ffffff;
  backdrop-filter: blur(8px);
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
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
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

.login__alert {
  margin-bottom: 16px;
}

@media (max-width: 960px) {
  .login__left {
    display: none;
  }

  .login__right {
    width: 100%;
  }
}
</style>
