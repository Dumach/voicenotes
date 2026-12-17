<template>
  <div
    role="button"
    tabindex="0"
    :aria-disabled="disabled"
    :aria-label="zoneLabel"
    class="relative w-80 h-40 border-2 border-dashed border-gray-400 rounded-xl flex flex-col items-center justify-center bg-white hover:border-gray-600 transition cursor-pointer focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-offset-2"
    :class="{ 'border-gray-700 bg-gray-50': dragging && !disabled, 'opacity-60 cursor-not-allowed': disabled }"
    @dragover.prevent="dragging = true"
    @dragleave.prevent="dragging = false"
    @drop.prevent="handleDrop"
    @click="openFilePicker"
    @keydown.enter.prevent="openFilePicker"
    @keydown.space.prevent="openFilePicker"
  >
    <div class="text-center">
      <svg
        aria-hidden="true"
        xmlns="http://www.w3.org/2000/svg"
        class="h-10 w-10 mx-auto mb-2 text-gray-600"
        fill="none"
        viewBox="0 0 24 24"
        stroke="currentColor"
      >
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          stroke-width="2"
          d="M7 16V4m0 0l-4 4m4-4l4 4M17 8v12m0 0l4-4m-4 4l-4-4"
        />
      </svg>
      <p class="text-sm font-medium">
        <span v-if="selectedFile">{{ selectedFile.name }}</span>
        <span v-else>Válasszon ki vagy húzzon ide egy hang- vagy videófájlt</span>
      </p>
    </div>
    <input
      ref="fileInput"
      type="file"
      accept="audio/*,video/*"
      class="hidden"
      @change="onFileChange"
    >
  </div>
</template>

<script setup>
  import { computed, ref } from 'vue';

  const props = defineProps({
    disabled: {
      type: Boolean,
      default: false,
    },
  });

  const emit = defineEmits(['file-selected']);
  const selectedFile = ref(null);
  const dragging = ref(false);
  const fileInput = ref(null);

  const zoneLabel = computed(() =>
    selectedFile.value
      ? `Kiválasztott fájl: ${selectedFile.value.name}. Fájlcseréhez kattintson ide.`
      : 'Válasszon ki vagy húzzon ide egy hang- vagy videófájlt'
  );

  function onFileChange(e) {
    selectedFile.value = e.target.files[0] || null;
    emit('file-selected', selectedFile.value);
  }

  function openFilePicker() {
    if (props.disabled) return;
    fileInput.value.click();
  }

  function handleDrop(e) {
    if (props.disabled) return;
    dragging.value = false;
    if (e.dataTransfer.files.length > 0) {
      selectedFile.value = e.dataTransfer.files[0];
      emit('file-selected', selectedFile.value);
    }
  }
</script>
