<script setup lang="ts">
import dayjs from 'dayjs'
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { changeMyPassword, getMyProfile, updateMyProfile, type UserProfileDetail } from '@/api/user'
import { useUserStore } from '@/store/user'
import { setUserRaw } from '@/utils/token'
import { isPhone } from '@/utils/validate'

const userStore = useUserStore()
const loading = ref(false)
const profile = ref<UserProfileDetail | null>(null)

const profileFormRef = ref<FormInstance>()
const passwordFormRef = ref<FormInstance>()
const profileSaving = ref(false)
const passwordSaving = ref(false)

const profileForm = reactive({
  real_name: '',
  phone: '',
})

const passwordForm = reactive({
  old_password: '',
  new_password: '',
  confirm_password: '',
})

const isDoctor = computed(() => profile.value?.role === 'doctor')
const roleText = computed(() => (profile.value?.role === 'admin' ? '管理员' : '医生'))

const profileRules = reactive<FormRules>({
  real_name: [
    { required: true, message: '请输入真实姓名', trigger: 'blur' },
    {
      validator: (_rule, value: string, callback) => {
        const length = value?.trim().length || 0
        if (length < 2 || length > 10) {
          callback(new Error('真实姓名长度需为2到10个字符'))
          return
        }
        callback()
      },
      trigger: 'blur',
    },
  ],
  phone: [
    { required: true, message: '请输入联系电话', trigger: 'blur' },
    {
      validator: (_rule, value: string, callback) => {
        if (!isPhone(value)) {
          callback(new Error('请输入11位手机号'))
          return
        }
        callback()
      },
      trigger: 'blur',
    },
  ],
})

const passwordRules = reactive<FormRules>({
  old_password: [{ required: true, message: '请输入原密码', trigger: 'blur' }],
  new_password: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    {
      validator: (_rule, value: string, callback) => {
        if (!/^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d]{6,16}$/.test(value || '')) {
          callback(new Error('密码需为6到16位字母和数字组合'))
          return
        }
        callback()
      },
      trigger: 'blur',
    },
  ],
  confirm_password: [
    { required: true, message: '请再次输入新密码', trigger: 'blur' },
    {
      validator: (_rule, value: string, callback) => {
        if (value !== passwordForm.new_password) {
          callback(new Error('两次输入的新密码不一致'))
          return
        }
        callback()
      },
      trigger: 'blur',
    },
  ],
})

function fillProfileForm(data: UserProfileDetail) {
  profileForm.real_name = data.real_name
  profileForm.phone = data.phone
}

async function fetchProfile() {
  loading.value = true
  try {
    const data = await getMyProfile()
    profile.value = data
    fillProfileForm(data)
  } finally {
    loading.value = false
  }
}

async function onSaveProfile() {
  await profileFormRef.value?.validate()
  profileSaving.value = true
  try {
    const data = await updateMyProfile({
      real_name: profileForm.real_name.trim(),
      phone: profileForm.phone.trim(),
    })
    profile.value = data
    fillProfileForm(data)
    userStore.user = {
      ...(userStore.user || {}),
      id: data.id,
      username: data.username,
      real_name: data.real_name,
      role: data.role,
      phone: data.phone,
      status: data.status,
      doctor_id: data.doctor_id ?? null,
    }
    setUserRaw(JSON.stringify(userStore.user))
    ElMessage.success('基本信息已更新')
  } finally {
    profileSaving.value = false
  }
}

async function onChangePassword() {
  await passwordFormRef.value?.validate()
  passwordSaving.value = true
  try {
    await changeMyPassword(passwordForm)
    ElMessage.success('密码修改成功，请牢记新密码')
    passwordForm.old_password = ''
    passwordForm.new_password = ''
    passwordForm.confirm_password = ''
    passwordFormRef.value?.clearValidate()
  } finally {
    passwordSaving.value = false
  }
}

function formatTime(value?: string) {
  if (!value) return '-'
  return dayjs(value).format('YYYY-MM-DD HH:mm:ss')
}

onMounted(() => {
  fetchProfile()
})
</script>

<template>
  <div class="profile-center" v-loading="loading">
    <el-card class="app-card">
      <template #header>
        <div class="app-card-header">
          <span class="app-card-title">账号基础信息</span>
        </div>
      </template>

      <el-form
        ref="profileFormRef"
        :model="profileForm"
        :rules="profileRules"
        label-width="100px"
        class="app-form--two-column"
      >
        <el-form-item label="用户名">
          <el-input :model-value="profile?.username || ''" disabled />
        </el-form-item>
        <el-form-item label="角色">
          <el-input :model-value="roleText" disabled />
        </el-form-item>
        <el-form-item label="真实姓名" prop="real_name">
          <el-input v-model="profileForm.real_name" maxlength="10" />
        </el-form-item>
        <el-form-item label="联系电话" prop="phone">
          <el-input v-model="profileForm.phone" maxlength="11" />
        </el-form-item>
        <el-form-item label="创建时间">
          <el-input :model-value="formatTime(profile?.create_time)" disabled />
        </el-form-item>
        <el-form-item label="更新时间">
          <el-input :model-value="formatTime(profile?.update_time)" disabled />
        </el-form-item>
      </el-form>

      <div class="profile-center__actions">
        <el-button type="primary" :loading="profileSaving" @click="onSaveProfile">保存基础信息</el-button>
      </div>
    </el-card>

    <el-card v-if="isDoctor && profile?.doctor_profile" class="app-card">
      <template #header>
        <div class="app-card-header">
          <span class="app-card-title">医生业务信息</span>
        </div>
      </template>

      <el-descriptions :column="3" border>
        <el-descriptions-item label="所属科室">
          {{ profile.doctor_profile.department }}
        </el-descriptions-item>
        <el-descriptions-item label="职称">
          {{ profile.doctor_profile.title }}
        </el-descriptions-item>
        <el-descriptions-item label="从业年限">
          {{ profile.doctor_profile.work_year }} 年
        </el-descriptions-item>
      </el-descriptions>
    </el-card>

    <el-card class="app-card" id="password-card">
      <template #header>
        <div class="app-card-header">
          <span class="app-card-title">修改密码</span>
        </div>
      </template>

      <el-form
        ref="passwordFormRef"
        :model="passwordForm"
        :rules="passwordRules"
        label-width="120px"
        class="profile-center__password-form"
      >
        <el-form-item label="原密码" prop="old_password">
          <el-input v-model="passwordForm.old_password" type="password" show-password maxlength="32" />
        </el-form-item>
        <el-form-item label="新密码" prop="new_password">
          <el-input v-model="passwordForm.new_password" type="password" show-password maxlength="16" />
        </el-form-item>
        <el-form-item label="确认新密码" prop="confirm_password">
          <el-input v-model="passwordForm.confirm_password" type="password" show-password maxlength="16" />
        </el-form-item>
      </el-form>

      <div class="profile-center__actions">
        <el-button type="primary" :loading="passwordSaving" @click="onChangePassword">修改密码</el-button>
      </div>
    </el-card>
  </div>
</template>

<style scoped lang="scss">
.profile-center {
  display: grid;
  gap: 20px;
}

.profile-center__actions {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}

.profile-center__password-form {
  max-width: 720px;
}
</style>
