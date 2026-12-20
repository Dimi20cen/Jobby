<script setup lang="ts">
import { onMounted, ref } from 'vue'

import { applicationService } from '../applicationService'
import ActivityHeatmap from '../components/ActivityHeatmap.vue'
import ApplicationTable from '../components/ApplicationTable.vue'
import JobbyNav from '../components/JobbyNav.vue'
import type { Application } from '../types'

const applications = ref<Application[]>([])
const isLoadingApplications = ref(true)
const errorMessage = ref('')

async function loadApplications() {
  isLoadingApplications.value = true
  errorMessage.value = ''

  try {
    applications.value = await applicationService.listApplications({
      sort: 'updated_at',
      order: 'desc',
    })
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : 'Could not load applications'
  } finally {
    isLoadingApplications.value = false
  }
}

async function deleteApplication(application: Application) {
  const shouldDeleteApplication = window.confirm(
    `Delete ${application.company} — ${application.role}?`,
  )

  if (!shouldDeleteApplication) {
    return
  }

  try {
    await applicationService.deleteApplication(application.id)
    applications.value = applications.value.filter(
      (currentApplication) => currentApplication.id !== application.id,
    )
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : 'Could not delete application'
  }
}

onMounted(loadApplications)
</script>

<template>
  <section class="min-h-screen bg-bg px-6 py-8 text-text lg:px-10">
    <div class="mx-auto grid max-w-6xl gap-6">
      <JobbyNav />

      <ActivityHeatmap :applications="applications" />

      <div
        v-if="isLoadingApplications"
        class="rounded border border-border bg-surface px-5 py-10 text-center text-sm text-text-dim"
      >
        Loading applications...
      </div>

      <div
        v-else-if="errorMessage"
        class="rounded border border-border bg-surface px-5 py-10 text-center text-sm text-text-dim"
      >
        {{ errorMessage }}
      </div>

      <ApplicationTable
        v-else
        :applications="applications"
        @delete="deleteApplication"
      />
    </div>
  </section>
</template>
