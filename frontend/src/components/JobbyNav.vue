<script setup lang="ts">
import { RouterLink } from 'vue-router'
</script>

<template>
  <nav class="flex flex-wrap items-center gap-2">
    <RouterLink
      to="/jobby"
      class="rounded border px-3 py-2 text-sm font-semibold transition"
      :class="$route.path === '/jobby'
        ? 'border-accent bg-accent-soft text-text'
        : 'border-border bg-surface text-text-dim hover:border-accent hover:text-text'"
    >
      Applications
    </RouterLink>
    <RouterLink
      to="/jobby/cvs"
      class="rounded border px-3 py-2 text-sm font-semibold transition"
      :class="$route.path === '/jobby/cvs'
        ? 'border-accent bg-accent-soft text-text'
        : 'border-border bg-surface text-text-dim hover:border-accent hover:text-text'"
    >
      CVs
    </RouterLink>
  </nav>
</template>
