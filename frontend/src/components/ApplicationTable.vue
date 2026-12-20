<script setup lang="ts">
import { Edit3, Plus, Trash2 } from '@lucide/vue'
import { computed, ref } from 'vue'
import { RouterLink } from 'vue-router'

import { formatUpdatedDate } from '../lib/dateFormatting'
import type { Application } from '../types'
import StatusPill from './StatusPill.vue'

const props = defineProps<{
  applications: Application[]
}>()

const emit = defineEmits<{
  delete: [application: Application]
}>()

const selectedLocation = ref('All')

const locationFilterOptions = computed(() => {
  const uniqueLocations = new Set(
    props.applications
      .map((application) => application.location)
      .filter((location): location is string => Boolean(location)),
  )

  return ['All', ...Array.from(uniqueLocations).sort()]
})

const filteredApplications = computed(() => {
  if (selectedLocation.value === 'All') {
    return props.applications
  }

  return props.applications.filter(
    (application) => application.location === selectedLocation.value,
  )
})
</script>

<template>
  <section class="overflow-hidden rounded border border-border bg-surface">
    <div class="grid grid-cols-[minmax(12rem,1.2fr)_minmax(10rem,1fr)_minmax(10rem,0.9fr)_9rem_5rem] items-center gap-4 border-b border-border px-5 py-3 text-sm font-semibold text-text-dim">
      <span>COMPANY</span>
      <span>ROLE</span>
      <label
        for="location-filter"
        class="flex min-w-0 items-center gap-3"
      >
        <span>LOCATION</span>
        <select
          id="location-filter"
          v-model="selectedLocation"
          class="h-8 min-w-0 flex-1 rounded border border-border bg-surface px-2 text-sm font-medium text-text outline-none focus:border-accent focus:ring-2 focus:ring-accent-soft"
        >
          <option
            v-for="locationFilterOption in locationFilterOptions"
            :key="locationFilterOption"
            :value="locationFilterOption"
          >
            {{ locationFilterOption }}
          </option>
        </select>
      </label>
      <span class="justify-self-start">STATUS</span>
      <RouterLink
        to="/jobby/new"
        class="inline-flex h-9 w-9 items-center justify-center justify-self-end rounded bg-accent text-surface transition hover:opacity-90"
        aria-label="Create application"
        title="Create application"
      >
        <Plus
          class="h-5 w-5"
          aria-hidden="true"
        />
      </RouterLink>
    </div>

    <div
      v-if="filteredApplications.length === 0"
      class="px-5 py-10 text-center text-sm text-text-dim"
    >
      No applications match this filter.
    </div>

    <div
      v-for="application in filteredApplications"
      :key="application.id"
      class="grid grid-cols-[minmax(12rem,1.2fr)_minmax(10rem,1fr)_minmax(10rem,0.9fr)_9rem_5rem] items-center gap-4 border-b border-border px-5 py-4 last:border-b-0 hover:bg-bg"
    >
      <RouterLink
        :to="`/jobby/${application.id}`"
        class="min-w-0"
      >
        <p class="truncate text-base font-semibold leading-5 text-text">{{ application.company }}</p>
        <p class="mt-1 text-sm text-text-dim">{{ formatUpdatedDate(application.updated_at) }}</p>
      </RouterLink>

      <RouterLink
        :to="`/jobby/${application.id}`"
        class="min-w-0 text-base leading-5 text-text"
      >
        <span class="line-clamp-2">{{ application.role }}</span>
      </RouterLink>

      <RouterLink
        :to="`/jobby/${application.id}`"
        class="min-w-0 text-base leading-5 text-text"
      >
        <span class="line-clamp-2">{{ application.location || 'Remote / unset' }}</span>
      </RouterLink>

      <StatusPill
        class="justify-self-start"
        :status="application.status"
      />

      <div class="flex justify-end gap-1">
        <RouterLink
          :to="{ path: `/jobby/${application.id}`, query: { edit: 'true' } }"
          class="inline-flex h-8 w-8 items-center justify-center rounded text-accent transition hover:bg-bg"
          aria-label="Edit application"
          title="Edit application"
        >
          <Edit3
            class="h-4 w-4"
            aria-hidden="true"
          />
        </RouterLink>
        <button
          type="button"
          class="inline-flex h-8 w-8 items-center justify-center rounded text-text-dim transition hover:bg-bg hover:text-text"
          aria-label="Delete application"
          title="Delete application"
          @click="emit('delete', application)"
        >
          <Trash2
            class="h-4 w-4"
            aria-hidden="true"
          />
        </button>
      </div>
    </div>
  </section>
</template>
