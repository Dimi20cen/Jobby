<script setup lang="ts">
import { Download, FilePlus2, Save, Trash2 } from '@lucide/vue'
import { computed, onMounted, ref } from 'vue'

import { applicationService } from '../applicationService'
import JobbyNav from '../components/JobbyNav.vue'
import { formatCompactDateTime } from '../lib/dateFormatting'
import type { CvSourceSummary } from '../types'

const visibleTabCount = 3

const cvSources = ref<CvSourceSummary[]>([])
const activeCvSourceSlug = ref('')
const markdownContent = ref('')
const originalMarkdownContent = ref('')
const isLoadingCvSources = ref(true)
const isLoadingMarkdownContent = ref(false)
const isSavingCvSource = ref(false)
const errorMessage = ref('')
const newCvSourceSlug = ref('')
const isCreatingCvSource = ref(false)

const visibleCvSourceTabs = computed(() => cvSources.value.slice(0, visibleTabCount))
const overflowCvSourceTabs = computed(() => cvSources.value.slice(visibleTabCount))
const activeCvSource = computed(() =>
  cvSources.value.find((cvSource) => cvSource.slug === activeCvSourceSlug.value),
)
const hasUnsavedChanges = computed(() => markdownContent.value !== originalMarkdownContent.value)

function shouldDiscardUnsavedChanges() {
  return !hasUnsavedChanges.value || window.confirm('Discard unsaved CV changes?')
}

function createInitialMarkdownContent(slug: string) {
  const role = slug
    .split(/[_-]+/)
    .filter(Boolean)
    .map((slugPart) => slugPart.charAt(0).toUpperCase() + slugPart.slice(1))
    .join(' ')

  return `---
role: ${role || 'New CV'}
---

## Experience

### Entry Title

- Describe the work.
`
}

async function loadCvSources(preferredSlug = activeCvSourceSlug.value) {
  isLoadingCvSources.value = true
  errorMessage.value = ''

  try {
    cvSources.value = await applicationService.listCvSources()
    const nextActiveSlug =
      preferredSlug && cvSources.value.some((cvSource) => cvSource.slug === preferredSlug)
        ? preferredSlug
        : cvSources.value[0]?.slug ?? ''

    if (nextActiveSlug) {
      await selectCvSource(nextActiveSlug)
    } else {
      activeCvSourceSlug.value = ''
      markdownContent.value = ''
      originalMarkdownContent.value = ''
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : 'Could not load CV sources'
  } finally {
    isLoadingCvSources.value = false
  }
}

async function selectCvSource(slug: string) {
  if (slug === activeCvSourceSlug.value) {
    return
  }

  if (!shouldDiscardUnsavedChanges()) {
    return
  }

  activeCvSourceSlug.value = slug
  isLoadingMarkdownContent.value = true
  errorMessage.value = ''

  try {
    const cvSource = await applicationService.getCvSource(slug)
    markdownContent.value = cvSource.markdown_content
    originalMarkdownContent.value = cvSource.markdown_content
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : 'Could not load CV source'
  } finally {
    isLoadingMarkdownContent.value = false
  }
}

async function saveCvSource() {
  if (!activeCvSourceSlug.value) {
    return
  }

  isSavingCvSource.value = true
  errorMessage.value = ''

  try {
    await applicationService.updateCvSource(activeCvSourceSlug.value, {
      markdown_content: markdownContent.value,
    })
    originalMarkdownContent.value = markdownContent.value
    await loadCvSources(activeCvSourceSlug.value)
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : 'Could not save CV source'
  } finally {
    isSavingCvSource.value = false
  }
}

async function createCvSource() {
  const slug = newCvSourceSlug.value.trim()
  if (!slug) {
    return
  }

  errorMessage.value = ''

  try {
    await applicationService.createCvSource({
      slug,
      markdown_content: createInitialMarkdownContent(slug),
    })
    newCvSourceSlug.value = ''
    isCreatingCvSource.value = false
    await loadCvSources(slug)
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : 'Could not create CV source'
  }
}

async function deleteCurrentCvSource() {
  if (!activeCvSourceSlug.value) {
    return
  }

  if (!shouldDiscardUnsavedChanges()) {
    return
  }

  const shouldDeleteCvSource = window.confirm(`Delete ${activeCvSourceSlug.value}?`)
  if (!shouldDeleteCvSource) {
    return
  }

  errorMessage.value = ''

  try {
    await applicationService.deleteCvSource(activeCvSourceSlug.value)
    await loadCvSources('')
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : 'Could not delete CV source'
  }
}

function downloadCurrentCvSource() {
  if (!activeCvSourceSlug.value) {
    return
  }

  window.location.href = applicationService.getCvSourceDownloadUrl(activeCvSourceSlug.value)
}

onMounted(() => loadCvSources())
</script>

<template>
  <section class="min-h-screen bg-bg px-6 py-8 text-text lg:px-10">
    <div class="mx-auto grid max-w-7xl gap-6">
      <JobbyNav />
      <div
        v-if="isCreatingCvSource"
        class="rounded border border-border bg-surface p-4"
      >
        <form
          class="flex flex-col gap-3 sm:flex-row"
          @submit.prevent="createCvSource"
        >
          <input
            v-model="newCvSourceSlug"
            class="min-h-10 min-w-0 flex-1 rounded border border-border bg-surface px-3 py-2 font-mono text-sm text-text outline-none transition focus:border-accent focus:ring-2 focus:ring-accent-soft"
            placeholder="ai_engineer"
          >
          <button
            type="submit"
            class="inline-flex h-10 items-center justify-center rounded border border-accent bg-accent px-4 text-sm font-semibold text-surface transition hover:border-text hover:bg-text"
          >
            Create
          </button>
        </form>
      </div>

      <div
        v-if="isLoadingCvSources"
        class="rounded border border-border bg-surface px-5 py-10 text-center text-sm text-text-dim"
      >
        Loading CVs...
      </div>

      <div
        v-else
        class="rounded border border-border bg-surface"
      >
        <div class="border-b border-border px-4 py-3">
          <div class="flex min-w-0 items-center gap-2 overflow-hidden">
            <button
              v-for="cvSource in visibleCvSourceTabs"
              :key="cvSource.slug"
              type="button"
              class="h-9 min-w-0 max-w-52 shrink truncate rounded border px-3 text-sm font-semibold transition"
              :class="cvSource.slug === activeCvSourceSlug
                ? 'border-accent bg-accent-soft text-text'
                : 'border-border bg-surface text-text-dim hover:border-accent hover:text-text'"
              @click="selectCvSource(cvSource.slug)"
            >
              {{ cvSource.slug }}
            </button>

            <select
              v-if="overflowCvSourceTabs.length > 0"
              class="h-9 max-w-44 shrink-0 rounded border border-border bg-surface px-3 text-sm text-text outline-none transition focus:border-accent focus:ring-2 focus:ring-accent-soft"
              :value="overflowCvSourceTabs.some((cvSource) => cvSource.slug === activeCvSourceSlug) ? activeCvSourceSlug : ''"
              @change="selectCvSource(($event.target as HTMLSelectElement).value)"
            >
              <option value="" disabled>
                More
              </option>
              <option
                v-for="cvSource in overflowCvSourceTabs"
                :key="cvSource.slug"
                :value="cvSource.slug"
              >
                {{ cvSource.slug }}
              </option>
            </select>

            <button
              type="button"
              class="inline-flex h-9 w-9 shrink-0 items-center justify-center rounded border border-accent bg-accent text-surface transition hover:border-text hover:bg-text"
              aria-label="New CV"
              title="New CV"
              @click="isCreatingCvSource = !isCreatingCvSource"
            >
              <FilePlus2 class="h-4 w-4" />
            </button>
          </div>
        </div>

        <div
          v-if="errorMessage"
          class="border-b border-border px-4 py-3 text-sm text-red-700"
        >
          {{ errorMessage }}
        </div>

        <div
          v-if="!activeCvSourceSlug"
          class="px-5 py-16 text-center text-sm text-text-dim"
        >
          No CV sources yet.
        </div>

        <div
          v-else
          class="grid gap-0 lg:grid-cols-[minmax(0,1fr)_18rem]"
        >
          <div class="border-b border-border lg:border-b-0 lg:border-r">
            <textarea
              v-model="markdownContent"
              class="min-h-[34rem] w-full resize-y border-0 bg-surface p-5 font-mono text-sm leading-6 text-text outline-none"
              :disabled="isLoadingMarkdownContent"
              spellcheck="false"
            />
          </div>

          <aside class="grid content-start gap-4 p-5 text-sm">
            <div>
              <div class="text-xs font-semibold uppercase text-text-dim">Role</div>
              <div class="mt-1 font-semibold text-text">{{ activeCvSource?.role ?? 'CV' }}</div>
            </div>
            <div>
              <div class="text-xs font-semibold uppercase text-text-dim">Slug</div>
              <div class="mt-1 font-mono text-text">{{ activeCvSourceSlug }}</div>
            </div>
            <div>
              <div class="text-xs font-semibold uppercase text-text-dim">PDF</div>
              <div class="mt-1 font-mono text-text">{{ activeCvSource?.filename }}</div>
            </div>
            <div>
              <div class="text-xs font-semibold uppercase text-text-dim">Updated</div>
              <div class="mt-1 font-mono text-text">
                {{ formatCompactDateTime(activeCvSource?.updated_at ?? null) }}
              </div>
            </div>
            <div
              v-if="hasUnsavedChanges"
              class="rounded border border-accent-soft bg-bg px-3 py-2 text-sm font-semibold text-text"
            >
              Unsaved changes
            </div>
            <div class="grid gap-2 pt-2">
              <button
                type="button"
                class="inline-flex h-10 items-center justify-center gap-2 rounded border border-border px-3 text-sm font-semibold text-text transition hover:border-accent"
                :disabled="!activeCvSourceSlug"
                @click="downloadCurrentCvSource"
              >
                <Download class="h-4 w-4" />
                Download
              </button>
              <button
                type="button"
                class="inline-flex h-10 items-center justify-center gap-2 rounded border px-3 text-sm font-semibold transition disabled:cursor-not-allowed disabled:opacity-60"
                :class="hasUnsavedChanges
                  ? 'border-accent bg-accent text-surface hover:border-text hover:bg-text'
                  : 'border-border bg-surface text-text-dim hover:border-accent hover:text-text'"
                :disabled="!activeCvSourceSlug || isSavingCvSource || !hasUnsavedChanges"
                @click="saveCvSource"
              >
                <Save class="h-4 w-4" />
                {{ isSavingCvSource ? 'Saving' : 'Save' }}
              </button>
              <button
                type="button"
                class="inline-flex h-10 items-center justify-center gap-2 rounded border border-border px-3 text-sm font-semibold text-text-dim transition hover:border-red-300 hover:text-red-700"
                :disabled="!activeCvSourceSlug"
                @click="deleteCurrentCvSource"
              >
                <Trash2 class="h-4 w-4" />
                Delete
              </button>
            </div>
          </aside>
        </div>
      </div>
    </div>
  </section>
</template>
