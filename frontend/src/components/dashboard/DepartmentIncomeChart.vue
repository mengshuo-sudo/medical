<script setup lang="ts">
import { computed } from 'vue'
import VChart from 'vue-echarts'
import { BarChart } from 'echarts/charts'
import { GridComponent, TooltipComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import { use } from 'echarts/core'

use([CanvasRenderer, BarChart, TooltipComponent, GridComponent])

const props = defineProps<{
  xData: string[]
  yData: number[]
}>()

const option = computed(() => ({
  tooltip: { trigger: 'axis' },
  grid: { left: 36, right: 18, top: 30, bottom: 30 },
  xAxis: {
    type: 'category',
    data: props.xData,
    axisLine: { lineStyle: { color: '#c7d6e2' } },
    axisLabel: { interval: 0, rotate: props.xData.length > 5 ? 18 : 0 },
  },
  yAxis: {
    type: 'value',
    splitLine: { lineStyle: { color: '#ebf1f6' } },
  },
  series: [
    {
      name: '科室收入',
      type: 'bar',
      data: props.yData,
      itemStyle: {
        color: '#0f9d8f',
        borderRadius: [8, 8, 0, 0],
      },
      barMaxWidth: 42,
    },
  ],
}))
</script>

<template>
  <VChart :option="option" autoresize />
</template>
