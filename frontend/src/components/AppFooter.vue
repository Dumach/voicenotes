<template>
  <footer class="w-screen px-8 py-4 min-h-16 flex items-center justify-center bg-stone-900 text-gray-300">
    <span class="text-sm">© {{ year }} VoiceNotes</span>
  </footer>
</template>

<script setup>
  import { computed } from 'vue';

  const year = computed(() => {
    return new Date().getFullYear();
  });
</script>
