<script setup lang="ts">
import dayjs from 'dayjs'
import { computed, onActivated, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import SearchBar from '@/components/common/SearchBar.vue'
import PaginationTable from '@/components/common/PaginationTable.vue'
import EditDialog from '@/components/common/EditDialog.vue'
import DetailTabsDialog from '@/components/common/DetailTabsDialog.vue'
import { getRecordPage, type RecordOut } from '@/api/record'
import {
  createLab,
  exportLabByMedical,
  getLabPage,
  getLabReport,
  updateLab,
  type LabCreate,
  type LabOut,
} from '@/api/lab'
import { formatDate, formatDateTime } from '@/utils/format'
import { useUserStore } from '@/store/user'
import { onRecordChanged } from '@/utils/domainEvents'

const userStore = useUserStore()
const isAdmin = computed(() => userStore.role === 'admin')

const query = reactive({
  medical_id: undefined as number | undefined,
  patient_name: '',
  check_time: '',
})

const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const list = ref<LabOut[]>([])
const loading = ref(false)

async function fetchList() {
  loading.value = true
  try {
    const data = await getLabPage({
      page: page.value,
      pageSize: pageSize.value,
      medical_id: query.medical_id,
      patient_name: query.patient_name || undefined,
      check_time: query.check_time || undefined,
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
  query.medical_id = undefined
  query.patient_name = ''
  query.check_time = ''
  page.value = 1
  fetchList()
}

const records = ref<RecordOut[]>([])
const recordLoading = ref(false)

async function fetchRecords() {
  recordLoading.value = true
  try {
    const data = await getRecordPage({
      page: 1,
      pageSize: 200,
    })
    records.value = data.list
  } finally {
    recordLoading.value = false
  }
}

async function refreshPageData() {
  await Promise.all([fetchRecords(), fetchList()])
}

const dialogVisible = ref(false)
const dialogTitle = ref('新增检查检验')
const confirmLoading = ref(false)
const formRef = ref<FormInstance>()
const form = reactive<LabCreate & { id?: number }>({
  medical_id: 0,
  check_item: '',
  result: '',
  check_doctor: '',
  check_time: dayjs().format('YYYY-MM-DD HH:mm:ss'),
})

const rules = reactive<FormRules>({
  medical_id: [{ required: true, message: '必须绑定病历', trigger: 'change' }],
  check_item: [{ required: true, message: '请输入检查项目', trigger: 'blur' }],
  result: [{ required: true, message: '请输入报告结果', trigger: 'blur' }],
  check_doctor: [{ required: true, message: '请输入检查医生', trigger: 'blur' }],
  check_time: [{ required: true, message: '请选择检查时间', trigger: 'change' }],
})

function fillForm(row?: LabOut) {
  form.id = row?.id
  form.medical_id = row?.medical_id ?? 0
  form.check_item = row?.check_item ?? ''
  form.result = row?.result ?? ''
  form.check_doctor = row?.check_doctor ?? ''
  form.check_time = row?.check_time ?? dayjs().format('YYYY-MM-DD HH:mm:ss')
}

async function onAdd() {
  await fetchRecords()
  dialogTitle.value = '新增检查检验'
  fillForm()
  dialogVisible.value = true
}

async function onEdit(row: LabOut) {
  await fetchRecords()
  dialogTitle.value = '编辑检查检验'
  fillForm(row)
  dialogVisible.value = true
}

async function onConfirm() {
  await formRef.value?.validate()
  confirmLoading.value = true
  try {
    const payload = {
      medical_id: form.medical_id,
      check_item: form.check_item,
      result: form.result,
      check_doctor: form.check_doctor,
      check_time: form.check_time,
    }
    if (form.id) {
      await updateLab(form.id, payload)
      ElMessage.success('报告已更新')
    } else {
      await createLab(payload)
      ElMessage.success('报告已新增')
    }
    dialogVisible.value = false
    await fetchList()
  } finally {
    confirmLoading.value = false
  }
}

function onCancel() {
  formRef.value?.resetFields()
}

const previewVisible = ref(false)
const previewLoading = ref(false)
const previewActive = ref('basic')
const previewData = ref<LabOut | null>(null)

async function openPreview(row: LabOut) {
  previewVisible.value = true
  previewActive.value = 'basic'
  previewLoading.value = true
  try {
    const data = await getLabReport(row.id)
    previewData.value = data.check
  } finally {
    previewLoading.value = false
  }
}

const disposeRecordChanged = onRecordChanged(async () => {
  await refreshPageData()
})

onMounted(async () => {
  await refreshPageData()
})

onActivated(async () => {
  await refreshPageData()
})

onBeforeUnmount(() => {
  disposeRecordChanged()
})
</script>

<template>
  <div>
    <SearchBar @search="onSearch" @reset="onReset">
      <el-form-item label="病历ID">
        <el-select v-model="query.medical_id" clearable filterable class="w-320" :loading="recordLoading">
          <el-option
            v-for="record in records"
            :key="record.id"
            :label="`${record.id} - ${record.patient_name} / ${record.doctor_name}`"
            :value="record.id"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="患者">
        <el-input v-model="query.patient_name" placeholder="按患者姓名查询" clearable class="w-220" />
      </el-form-item>
      <el-form-item label="日期">
        <el-date-picker
          v-model="query.check_time"
          type="date"
          value-format="YYYY-MM-DD"
          format="YYYY-MM-DD"
          class="w-220"
        />
      </el-form-item>
    </SearchBar>

    <PaginationTable
      title="检查检验列表"
      :list="list"
      :total="total"
      :page="page"
      :page-size="pageSize"
      :loading="loading"
      @update:page="(v) => { page = v; fetchList() }"
      @update:page-size="(v) => { pageSize = v; page = 1; fetchList() }"
    >
      <template #header-extra>
        <el-button type="primary" @click="onAdd">新增检查检验</el-button>
      </template>

      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="medical_id" label="病历ID" width="90" />
      <el-table-column prop="patient_name" label="患者" width="120" />
      <el-table-column prop="doctor_name" label="接诊医生" width="120" />
      <el-table-column prop="check_item" label="检查项目" min-width="180" show-overflow-tooltip />
      <el-table-column label="检查日期" width="170">
        <template #default="{ row }">{{ formatDateTime(row.check_time) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="260" align="right">
        <template #default="{ row }">
          <el-button type="primary" link @click="openPreview(row)">预览</el-button>
          <el-button v-if="isAdmin" type="primary" link @click="exportLabByMedical(row.medical_id)">导出</el-button>
          <el-button type="primary" link @click="onEdit(row)">编辑</el-button>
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
      <el-form ref="formRef" :model="form" :rules="rules" label-width="90px" label-position="left">
        <el-form-item label="绑定病历" prop="medical_id">
          <el-select v-model="form.medical_id" filterable class="w-360" :loading="recordLoading">
            <el-option
              v-for="record in records"
              :key="record.id"
              :label="`${record.id} - ${record.patient_name} / ${record.doctor_name}`"
              :value="record.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="检查项目" prop="check_item">
          <el-input v-model="form.check_item" maxlength="100" show-word-limit />
        </el-form-item>
        <el-form-item label="检查医生" prop="check_doctor">
          <el-input v-model="form.check_doctor" maxlength="50" />
        </el-form-item>
        <el-form-item label="检查时间" prop="check_time">
          <el-date-picker
            v-model="form.check_time"
            type="datetime"
            value-format="YYYY-MM-DD HH:mm:ss"
            format="YYYY-MM-DD HH:mm:ss"
            class="w-320"
          />
        </el-form-item>
        <el-form-item label="报告结果" prop="result">
          <el-input v-model="form.result" type="textarea" :rows="8" maxlength="2000" show-word-limit />
        </el-form-item>
      </el-form>
    </EditDialog>

    <DetailTabsDialog
      v-model="previewVisible"
      title="报告预览"
      :loading="previewLoading"
      :active-name="previewActive"
      @update:active-name="(v) => (previewActive = v)"
    >
      <el-tab-pane label="基础信息" name="basic">
        <el-descriptions v-if="previewData" :column="2" border>
          <el-descriptions-item label="病历ID">{{ previewData.medical_id }}</el-descriptions-item>
          <el-descriptions-item label="患者">{{ previewData.patient_name }}</el-descriptions-item>
          <el-descriptions-item label="接诊医生">{{ previewData.doctor_name }}</el-descriptions-item>
          <el-descriptions-item label="就诊日期">{{ formatDate(previewData.visit_date || '') }}</el-descriptions-item>
          <el-descriptions-item label="检查项目">{{ previewData.check_item }}</el-descriptions-item>
          <el-descriptions-item label="检查时间">{{ formatDateTime(previewData.check_time) }}</el-descriptions-item>
        </el-descriptions>
      </el-tab-pane>
      <el-tab-pane label="报告内容" name="report">
        <div v-if="previewData" class="lab-report">
          <h3>{{ previewData.check_item }}</h3>
          <p>{{ previewData.result }}</p>
          <div class="lab-report__footer">检查医生：{{ previewData.check_doctor }}</div>
        </div>
      </el-tab-pane>
    </DetailTabsDialog>
  </div>
</template>

<style scoped lang="scss">
.lab-report {
  line-height: 1.8;
  white-space: pre-wrap;
}

.lab-report__footer {
  margin-top: 16px;
  color: var(--app-text-secondary);
}
</style>
