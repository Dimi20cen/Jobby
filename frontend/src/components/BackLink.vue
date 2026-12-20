<script setup lang="ts">
import { ArrowLeft } from '@lucide/vue'
import { RouterLink } from 'vue-router'
</script>

<template>
  <RouterLink
    to="/jobby"
    class="inline-flex items-center gap-2 text-sm font-medium text-text-dim transition-colors hover:text-text"
  >
    <ArrowLeft
      class="h-4 w-4"
      aria-hidden="true"
    />
    Applications
  </RouterLink>
</template>
