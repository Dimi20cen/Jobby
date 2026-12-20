<script setup lang="ts">
import type { ApplicationStatus } from '../types'

defineProps<{
  status: ApplicationStatus
}>()

const statusLabels: Record<ApplicationStatus, string> = {
  applied: 'Applied',
  interviewing: 'Interviewing',
  offered: 'Offered',
  rejected: 'Rejected',
}
</script>

<template>
  <span class="inline-flex h-7 items-center rounded-full bg-accent-soft px-3 text-sm font-medium leading-none text-text">
    {{ statusLabels[status] }}
  </span>
</template>
