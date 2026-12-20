<script setup lang="ts">
withDefaults(
  defineProps<{
    inputId: string
    label: string
    modelValue: string
    type?: string
    rows?: number
    multiline?: boolean
    placeholder?: string
  }>(),
  {
    type: 'text',
    rows: 4,
    multiline: false,
    placeholder: '',
  },
)

defineEmits<{
  'update:modelValue': [value: string]
}>()
</script>

<template>
  <label
    :for="inputId"
    class="grid gap-2"
  >
    <span class="text-sm font-medium text-text-dim">{{ label }}</span>
    <textarea
      v-if="multiline"
      :id="inputId"
      :rows="rows"
      :value="modelValue"
      :placeholder="placeholder"
      class="min-h-28 w-full resize-y rounded border border-border bg-surface px-3 py-2 text-base text-text outline-none transition focus:border-accent focus:ring-2 focus:ring-accent-soft"
      @input="$emit('update:modelValue', ($event.target as HTMLTextAreaElement).value)"
    />
    <input
      v-else
      :id="inputId"
      :type="type"
      :value="modelValue"
      :placeholder="placeholder"
      class="h-10 w-full rounded border border-border bg-surface px-3 text-base text-text outline-none transition focus:border-accent focus:ring-2 focus:ring-accent-soft"
      @input="$emit('update:modelValue', ($event.target as HTMLInputElement).value)"
    />
  </label>
</template>
