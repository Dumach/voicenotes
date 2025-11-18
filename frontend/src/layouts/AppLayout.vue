<template>
  <div class="h-screen bg-gray-100 flex flex-col">
    <AppHeader />
    <slot class="grow"></slot>
    <AppFooter />
  </div>
</template>

<script setup>
  import AppHeader from '@/components/AppHeader.vue';
  import AppFooter from '@/components/AppFooter.vue';
</script>
