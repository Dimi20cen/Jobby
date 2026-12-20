<script setup lang="ts">
import { Save, Trash2 } from '@lucide/vue'
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { applicationService } from '../applicationService'
import BackLink from '../components/BackLink.vue'
import FieldGroup from '../components/FieldGroup.vue'
import { formatAppliedDate } from '../lib/dateFormatting'
import {
  applicationStatuses,
  type Application,
  type ApplicationRequest,
} from '../types'

const route = useRoute()
const router = useRouter()

const application = ref<Application | null>(null)
const isLoadingApplication = ref(false)
const isSavingApplication = ref(false)
const errorMessage = ref('')

const applicationForm = reactive({
  company: '',
  role: '',
  status: 'applied',
  location: '',
  jobDescription: '',
  notes: '',
  url: '',
})

const applicationId = computed(() => String(route.params.id ?? ''))
const isCreateMode = computed(() => route.path === '/jobby/new')

function resetApplicationForm() {
  application.value = null
  applicationForm.company = ''
  applicationForm.role = ''
  applicationForm.status = 'applied'
  applicationForm.location = ''
  applicationForm.jobDescription = ''
  applicationForm.notes = ''
  applicationForm.url = ''
}

function populateApplicationForm(nextApplication: Application) {
  application.value = nextApplication
  applicationForm.company = nextApplication.company
  applicationForm.role = nextApplication.role
  applicationForm.status = nextApplication.status
  applicationForm.location = nextApplication.location ?? ''
  applicationForm.jobDescription = nextApplication.job_description ?? ''
  applicationForm.notes = nextApplication.notes ?? ''
  applicationForm.url = nextApplication.url ?? ''
}

function createApplicationRequest(): ApplicationRequest {
  return {
    company: applicationForm.company,
    role: applicationForm.role,
    status: applicationForm.status as ApplicationRequest['status'],
    location: applicationForm.location,
    job_description: applicationForm.jobDescription,
    notes: applicationForm.notes,
    url: applicationForm.url,
  }
}

async function loadApplication() {
  errorMessage.value = ''

  if (isCreateMode.value) {
    resetApplicationForm()
    return
  }

  if (!applicationId.value) {
    errorMessage.value = 'Invalid application id'
    return
  }

  isLoadingApplication.value = true

  try {
    const loadedApplication = await applicationService.getApplication(applicationId.value)
    populateApplicationForm(loadedApplication)
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : 'Could not load application'
  } finally {
    isLoadingApplication.value = false
  }
}

async function saveApplication() {
  errorMessage.value = ''
  isSavingApplication.value = true

  try {
    const applicationRequest = createApplicationRequest()
    const savedApplication = isCreateMode.value
      ? await applicationService.createApplication(applicationRequest)
      : await applicationService.updateApplication(applicationId.value, applicationRequest)

    populateApplicationForm(savedApplication)

    if (isCreateMode.value) {
      await router.replace(`/jobby/${savedApplication.id}`)
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : 'Could not save application'
  } finally {
    isSavingApplication.value = false
  }
}

async function deleteCurrentApplication() {
  if (!application.value) {
    return
  }

  const shouldDeleteApplication = window.confirm(
    `Delete ${application.value.company} — ${application.value.role}?`,
  )

  if (!shouldDeleteApplication) {
    return
  }

  try {
    await applicationService.deleteApplication(application.value.id)
    await router.push('/jobby')
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : 'Could not delete application'
  }
}

watch(() => route.fullPath, loadApplication)
onMounted(loadApplication)
</script>

<template>
  <section class="min-h-screen bg-bg px-6 py-8 text-text lg:px-10">
    <div class="mx-auto grid max-w-7xl gap-8">
      <BackLink />

      <div
        v-if="isLoadingApplication"
        class="rounded border border-border bg-surface px-5 py-10 text-center text-sm text-text-dim"
      >
        Loading application...
      </div>

      <div
        v-else
        class="grid gap-8"
      >
        <header class="grid gap-4 border-b border-border pb-6">
          <div class="grid gap-3 lg:grid-cols-[minmax(0,1fr)_12rem] lg:items-start">
            <div class="grid gap-3">
              <input
                v-model="applicationForm.company"
                class="min-w-0 rounded border border-transparent bg-transparent px-0 text-lg font-semibold text-text outline-none transition focus:border-accent focus:bg-surface focus:px-3 focus:ring-2 focus:ring-accent-soft"
                placeholder="Company"
              />
              <input
                v-model="applicationForm.role"
                class="min-w-0 rounded border border-transparent bg-transparent px-0 text-base text-text outline-none transition focus:border-accent focus:bg-surface focus:px-3 focus:ring-2 focus:ring-accent-soft"
                placeholder="Role"
              />
              <p class="font-mono text-sm text-text-dim">
                {{ formatAppliedDate(application?.created_at ?? null) }}
              </p>
            </div>

            <label
              for="application-status"
              class="grid gap-2"
            >
              <span class="text-sm font-medium text-text-dim">Status</span>
              <select
                id="application-status"
                v-model="applicationForm.status"
                class="h-10 rounded border border-border bg-surface px-3 text-base text-text outline-none focus:border-accent focus:ring-2 focus:ring-accent-soft"
              >
                <option
                  v-for="applicationStatus in applicationStatuses"
                  :key="applicationStatus"
                  :value="applicationStatus"
                >
                  {{ applicationStatus }}
                </option>
              </select>
            </label>
          </div>

          <p
            v-if="errorMessage"
            class="rounded border border-border bg-surface px-4 py-3 text-sm text-text-dim"
          >
            {{ errorMessage }}
          </p>
        </header>

        <div class="grid max-w-3xl gap-8">
          <form
            class="grid gap-4"
            @submit.prevent="saveApplication"
          >
            <FieldGroup
              input-id="application-location"
              v-model="applicationForm.location"
              label="Location"
              placeholder="Remote, Athens, Helsinki..."
            />
            <FieldGroup
              input-id="application-job-description"
              v-model="applicationForm.jobDescription"
              label="Job description"
              multiline
              :rows="8"
            />
            <FieldGroup
              input-id="application-notes"
              v-model="applicationForm.notes"
              label="Notes"
              multiline
              :rows="6"
            />
            <FieldGroup
              input-id="application-url"
              v-model="applicationForm.url"
              label="URL"
              type="url"
              placeholder="https://..."
            />

            <div class="flex flex-wrap gap-3 pt-2">
              <button
                type="submit"
                class="inline-flex h-10 items-center gap-2 rounded bg-accent px-4 text-sm font-semibold text-surface transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-60"
                :disabled="isSavingApplication"
              >
                <Save
                  class="h-4 w-4"
                  aria-hidden="true"
                />
                {{ isSavingApplication ? 'Saving' : 'Save' }}
              </button>

              <button
                v-if="!isCreateMode"
                type="button"
                class="inline-flex h-10 items-center gap-2 rounded border border-border bg-surface px-4 text-sm font-semibold text-text-dim transition hover:text-text"
                @click="deleteCurrentApplication"
              >
                <Trash2
                  class="h-4 w-4"
                  aria-hidden="true"
                />
                Delete
              </button>
            </div>
          </form>

        </div>
      </div>
    </div>
  </section>
</template>
