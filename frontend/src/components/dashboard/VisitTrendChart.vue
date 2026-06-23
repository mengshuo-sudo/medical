<script setup lang="ts">
import { computed } from 'vue'
import VChart from 'vue-echarts'
import { LineChart } from 'echarts/charts'
import { GridComponent, TooltipComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import { use } from 'echarts/core'

use([CanvasRenderer, LineChart, TooltipComponent, GridComponent])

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
  },
  yAxis: {
    type: 'value',
    splitLine: { lineStyle: { color: '#ebf1f6' } },
  },
  series: [
    {
      name: '就诊量',
      type: 'line',
      smooth: true,
      data: props.yData,
      symbolSize: 8,
      lineStyle: { width: 3, color: '#1677ff' },
      areaStyle: { color: 'rgba(22, 119, 255, 0.12)' },
      itemStyle: { color: '#1677ff' },
    },
  ],
}))
</script>

<template>
  <VChart :option="option" autoresize />
</template>
