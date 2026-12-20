<script setup lang="ts">
import { computed } from 'vue'

import { formatCompactDate } from '../lib/dateFormatting'
import type { Application } from '../types'

const props = defineProps<{
  applications: Application[]
}>()

const heatmapDays = computed(() => {
  const applicationCountsByDate = new Map<string, number>()

  for (const application of props.applications) {
    const applicationDateKey = application.created_at.slice(0, 10)
    applicationCountsByDate.set(
      applicationDateKey,
      (applicationCountsByDate.get(applicationDateKey) ?? 0) + 1,
    )
  }

  const lastThirtyDays = Array.from({ length: 30 }, (_, dayIndex) => {
    const date = new Date()
    date.setDate(date.getDate() - (29 - dayIndex))
    const dateKey = date.toISOString().slice(0, 10)
    const count = applicationCountsByDate.get(dateKey) ?? 0

    return {
      dateKey,
      count,
      title: `${formatCompactDate(date.toISOString())}: ${count} applications`,
    }
  })

  const firstWeekdayOffset = new Date(`${lastThirtyDays[0].dateKey}T00:00:00`).getDay()
  const paddedDays = [
    ...Array.from({ length: firstWeekdayOffset }, (_, emptyCellIndex) => ({
      key: `empty-${emptyCellIndex}`,
      day: null,
    })),
    ...lastThirtyDays.map((day) => ({
      key: day.dateKey,
      day,
    })),
  ]

  return paddedDays
})

function getIntensityClass(count: number) {
  if (count >= 5) {
    return 'bg-text'
  }

  if (count >= 3) {
    return 'bg-accent'
  }

  if (count >= 1) {
    return 'bg-accent-soft'
  }

  return 'bg-border'
}
</script>

<template>
  <section class="rounded border border-border bg-surface px-5 py-4">
    <div class="grid gap-5 md:grid-cols-[minmax(12rem,1fr)_auto] md:items-center">
      <div>
        <div class="flex items-baseline gap-3">
          <h1 class="text-lg font-semibold text-text">Applications</h1>
          <p class="font-mono text-sm text-text-dim">{{ applications.length }} total</p>
        </div>
        <p class="mt-1 text-sm text-text-dim">Last 30 days</p>
      </div>

      <div class="grid gap-3">
        <div class="grid grid-flow-col grid-rows-7 justify-start gap-1.5 overflow-x-auto">
          <div
            v-for="heatmapCell in heatmapDays"
            :key="heatmapCell.key"
            class="h-3.5 w-3.5 rounded-sm border border-border"
            :class="heatmapCell.day ? getIntensityClass(heatmapCell.day.count) : 'border-transparent bg-transparent'"
            :title="heatmapCell.day?.title"
          />
        </div>

        <div class="flex items-center justify-end gap-2 text-sm text-text-dim">
          <span>Less</span>
          <span class="h-3 w-3 rounded-sm border border-border bg-border" />
          <span class="h-3 w-3 rounded-sm border border-border bg-accent-soft" />
          <span class="h-3 w-3 rounded-sm border border-border bg-accent" />
          <span class="h-3 w-3 rounded-sm border border-border bg-text" />
          <span>More</span>
        </div>
      </div>
    </div>
  </section>
</template>
