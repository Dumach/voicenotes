<template>
  <nav class="flex gap-4 px-8 py-2 mb-4 border-gray-300 border-b">
    <router-link
      class="p-2"
      exact-active-class="border-b-2 border-blue-700"
      :to="{ name: 'home' }"
    >
      VoiceNotes
    </router-link>

    <router-link
      class="p-2"
      exact-active-class="border-b-2 border-blue-700"
      :to="{ name: 'transcription' }"
    >
      Transcriptions
    </router-link>
    <router-link
      class="p-2"
      exact-active-class="border-b-2 border-blue-700"
      :to="{ name: 'audio' }"
    >
      Audios
    </router-link>
  </nav>
</template>

<script setup>
  import { computed } from 'vue';
  import { useRoute, useRouter } from 'vue-router';

  const route = useRoute();

  const path = computed(() => route.path);
</script>
