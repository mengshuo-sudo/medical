<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import SearchBar from '@/components/common/SearchBar.vue'
import PaginationTable from '@/components/common/PaginationTable.vue'
import EditDialog from '@/components/common/EditDialog.vue'
import ConfirmDangerButton from '@/components/common/ConfirmDangerButton.vue'
import { createUser, deleteUser, getUserPage, updateUser, type UserCreate, type UserOut } from '@/api/user'

const query = reactive({
  keyword: '',
  role: '',
})

const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const list = ref<UserOut[]>([])
const loading = ref(false)

async function fetchList() {
  loading.value = true
  try {
    const data = await getUserPage({
      page: page.value,
      pageSize: pageSize.value,
      keyword: query.keyword || undefined,
      role: query.role || undefined,
    })
    list.value = data.list
    total.value = data.total
    page.value = data.page
    pageSize.value = data.pageSize
  } finally {
    loading.value = false
  }
}

function onSearch() {
  page.value = 1
  fetchList()
}

function onReset() {
  query.keyword = ''
  query.role = ''
  page.value = 1
  fetchList()
}

const dialogVisible = ref(false)
const dialogTitle = ref('新增用户')
const confirmLoading = ref(false)
const formRef = ref<FormInstance>()
const form = reactive<UserCreate & { id?: number }>({
  username: '',
  password: '',
  real_name: '',
  role: 'doctor',
  phone: '',
})

const rules = reactive<FormRules>({
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [
    {
      validator: (_rule, value, callback) => {
        if (!form.id && !value) {
          callback(new Error('请输入密码'))
          return
        }
        if (value && value.length < 6) {
          callback(new Error('密码长度不能少于6位'))
          return
        }
        callback()
      },
      trigger: 'blur',
    },
  ],
  real_name: [{ required: true, message: '请输入真实姓名', trigger: 'blur' }],
  role: [{ required: true, message: '请选择角色', trigger: 'change' }],
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1\d{10}$/, message: '手机号格式不正确', trigger: 'blur' },
  ],
})

function fillForm(row?: UserOut) {
  if (!row) {
    form.id = undefined
    form.username = ''
    form.password = ''
    form.real_name = ''
    form.role = 'doctor'
    form.phone = ''
    return
  }
  form.id = row.id
  form.username = row.username
  form.password = ''
  form.real_name = row.real_name
  form.role = row.role as 'doctor' | 'admin'
  form.phone = row.phone
}

function onAdd() {
  dialogTitle.value = '新增用户'
  fillForm()
  dialogVisible.value = true
}

function onEdit(row: UserOut) {
  dialogTitle.value = '编辑用户'
  fillForm(row)
  dialogVisible.value = true
}

async function onConfirm() {
  await formRef.value?.validate()
  confirmLoading.value = true
  try {
    if (form.id) {
      const payload: Partial<UserCreate> = {
        username: form.username,
        real_name: form.real_name,
        role: form.role,
        phone: form.phone,
      }
      if (form.password) {
        payload.password = form.password
      }
      await updateUser(form.id, payload)
      ElMessage.success('修改成功')
    } else {
      await createUser({
        username: form.username,
        password: form.password,
        real_name: form.real_name,
        role: form.role,
        phone: form.phone,
      })
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    fetchList()
  } finally {
    confirmLoading.value = false
  }
}

function onCancel() {
  formRef.value?.resetFields()
}

async function onDelete(row: UserOut) {
  await deleteUser(row.id)
  ElMessage.success('删除成功')
  fetchList()
}

onMounted(() => {
  fetchList()
})
</script>

<template>
  <SearchBar :loading="loading" @search="onSearch" @reset="onReset">
    <el-form-item label="关键词">
      <el-input v-model="query.keyword" placeholder="用户名 / 姓名 / 手机号" clearable class="w-280" />
    </el-form-item>
    <el-form-item label="角色">
      <el-select v-model="query.role" clearable class="w-220">
        <el-option label="管理员" value="admin" />
        <el-option label="医生" value="doctor" />
      </el-select>
    </el-form-item>
  </SearchBar>

  <PaginationTable
    title="用户管理"
    :list="list"
    :total="total"
    :page="page"
    :page-size="pageSize"
    :loading="loading"
    @update:page="
      (v) => {
        page = v
        fetchList()
      }
    "
    @update:page-size="
      (v) => {
        pageSize = v
        page = 1
        fetchList()
      }
    "
  >
    <template #header-extra>
      <el-button type="primary" @click="onAdd">新增用户</el-button>
    </template>

    <el-table-column prop="id" label="ID" width="80" />
    <el-table-column prop="username" label="用户名" min-width="140" />
    <el-table-column prop="real_name" label="真实姓名" min-width="140" />
    <el-table-column prop="role" label="角色" width="100">
      <template #default="{ row }">
        <el-tag :type="row.role === 'admin' ? 'danger' : 'primary'">
          {{ row.role === 'admin' ? '管理员' : '医生' }}
        </el-tag>
      </template>
    </el-table-column>
    <el-table-column prop="phone" label="手机号" width="140" />
    <el-table-column prop="create_time" label="创建时间" width="170" />
    <el-table-column label="操作" width="180" align="right">
      <template #default="{ row }">
        <el-button type="primary" link @click="onEdit(row)">编辑</el-button>
        <ConfirmDangerButton
          text="删除"
          confirm-text="确认删除该用户吗？删除后不可恢复。"
          @confirm="onDelete(row)"
        />
      </template>
    </el-table-column>
  </PaginationTable>

  <EditDialog
    v-model="dialogVisible"
    :title="dialogTitle"
    :confirm-loading="confirmLoading"
    @confirm="onConfirm"
    @cancel="onCancel"
  >
    <el-form ref="formRef" :model="form" :rules="rules" label-width="90px" label-position="left" class="app-form--two-column">
      <el-form-item label="用户名" prop="username">
        <el-input v-model="form.username" maxlength="50" />
      </el-form-item>
      <el-form-item label="真实姓名" prop="real_name">
        <el-input v-model="form.real_name" maxlength="50" />
      </el-form-item>
      <el-form-item label="手机号" prop="phone">
        <el-input v-model="form.phone" maxlength="11" />
      </el-form-item>
      <el-form-item label="角色" prop="role">
        <el-select v-model="form.role" class="w-220">
          <el-option label="管理员" value="admin" />
          <el-option label="医生" value="doctor" />
        </el-select>
      </el-form-item>
      <el-form-item :label="form.id ? '重置密码' : '密码'" prop="password">
        <el-input
          v-model="form.password"
          type="password"
          show-password
          maxlength="32"
          :placeholder="form.id ? '不修改可留空' : '请输入密码'"
        />
      </el-form-item>
    </el-form>
  </EditDialog>
</template>
