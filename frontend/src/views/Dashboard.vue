<script setup lang="ts">
import { computed, defineAsyncComponent, onMounted, ref } from 'vue'
import { getDashboardSummary, getDepartmentIncomeStat, getVisitStat, type DashboardSummary } from '@/api/dashboard'
import { useUserStore } from '@/store/user'

const VisitTrendChart = defineAsyncComponent(() => import('@/components/dashboard/VisitTrendChart.vue'))
const DepartmentIncomeChart = defineAsyncComponent(() => import('@/components/dashboard/DepartmentIncomeChart.vue'))

const userStore = useUserStore()
const loading = ref(false)
const summary = ref<DashboardSummary>({
  patient_total: 0,
  doctor_total: 0,
  record_total: 0,
  unpaid_bill_total: 0,
  today_visit_total: 0,
  today_income: 0,
})
const visitStat = ref({ x: [] as string[], y: [] as number[] })
const incomeStat = ref({ x: [] as string[], y: [] as number[] })

async function fetchDashboard() {
  loading.value = true
  try {
    const [summaryData, visitData, incomeData] = await Promise.all([
      getDashboardSummary(),
      getVisitStat(),
      getDepartmentIncomeStat(),
    ])
    summary.value = summaryData
    visitStat.value = visitData
    incomeStat.value = incomeData
  } finally {
    loading.value = false
  }
}

const cards = computed(() => [
  { label: '患者档案', value: summary.value.patient_total, accent: 'linear-gradient(135deg, #1677ff, #66b1ff)' },
  { label: '医生账号', value: summary.value.doctor_total, accent: 'linear-gradient(135deg, #0f9d8f, #61cdbb)' },
  { label: '病历总数', value: summary.value.record_total, accent: 'linear-gradient(135deg, #ff8a34, #ffb56b)' },
  { label: '未结算账单', value: summary.value.unpaid_bill_total, accent: 'linear-gradient(135deg, #ef4444, #f87171)' },
])

onMounted(() => {
  fetchDashboard()
})
</script>

<template>
  <div class="dashboard" v-loading="loading">
    <section class="dashboard__hero">
      <div>
        <div class="app-page-title">医院综合业务首页</div>
        <div class="dashboard__hero-sub">
          当前登录：{{ userStore.user?.real_name || userStore.user?.username || '-' }} / {{ userStore.role || '-' }}
        </div>
      </div>
      <div class="dashboard__hero-side">
        <div class="dashboard__hero-metric">
          <span>今日就诊</span>
          <strong>{{ summary.today_visit_total }}</strong>
        </div>
        <div class="dashboard__hero-metric">
          <span>今日收入</span>
          <strong>¥{{ summary.today_income.toFixed(2) }}</strong>
        </div>
      </div>
    </section>

    <section class="dashboard__cards">
      <el-card v-for="card in cards" :key="card.label" class="dashboard__card">
        <div class="dashboard__card-top">
          <span>{{ card.label }}</span>
          <div class="dashboard__card-dot" :style="{ background: card.accent }" />
        </div>
        <div class="dashboard__card-value">{{ card.value }}</div>
      </el-card>
    </section>

    <section class="dashboard__charts">
      <el-card class="dashboard__chart-card">
        <template #header>
          <div class="app-card-header">
            <span class="app-card-title">月度就诊趋势</span>
          </div>
        </template>
        <VisitTrendChart class="dashboard__chart" :x-data="visitStat.x" :y-data="visitStat.y" />
      </el-card>

      <el-card class="dashboard__chart-card">
        <template #header>
          <div class="app-card-header">
            <span class="app-card-title">科室收入分布</span>
          </div>
        </template>
        <DepartmentIncomeChart class="dashboard__chart" :x-data="incomeStat.x" :y-data="incomeStat.y" />
      </el-card>
    </section>
  </div>
</template>

<style scoped lang="scss">
.dashboard {
  display: grid;
  gap: 20px;
}

.dashboard__hero {
  display: flex;
  justify-content: space-between;
  gap: 20px;
  padding: 24px 28px;
  border-radius: 24px;
  background:
    radial-gradient(circle at right top, rgba(255, 255, 255, 0.28), transparent 30%),
    linear-gradient(135deg, #0f4c81 0%, #1677ff 50%, #7ec8ff 100%);
  color: #ffffff;
}

.dashboard__hero-sub {
  margin-top: 10px;
  color: rgba(255, 255, 255, 0.88);
}

.dashboard__hero-side {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.dashboard__hero-metric {
  min-width: 140px;
  padding: 16px 18px;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.14);
  backdrop-filter: blur(8px);
}

.dashboard__hero-metric span {
  display: block;
  font-size: 13px;
  color: rgba(255, 255, 255, 0.86);
}

.dashboard__hero-metric strong {
  display: block;
  margin-top: 8px;
  font-size: 28px;
}

.dashboard__cards {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}

.dashboard__card {
  overflow: hidden;
}

.dashboard__card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  color: var(--app-text-secondary);
}

.dashboard__card-dot {
  width: 14px;
  height: 14px;
  border-radius: 999px;
}

.dashboard__card-value {
  margin-top: 16px;
  font-size: 32px;
  font-weight: 800;
  color: var(--app-text-primary);
}

.dashboard__charts {
  display: grid;
  grid-template-columns: 1.1fr 0.9fr;
  gap: 20px;
}

.dashboard__chart-card :deep(.el-card__body) {
  padding-top: 8px;
}

.dashboard__chart {
  height: 320px;
}

@media (max-width: 1100px) {
  .dashboard__cards,
  .dashboard__charts {
    grid-template-columns: 1fr;
  }

  .dashboard__hero {
    flex-direction: column;
  }
}
</style>
