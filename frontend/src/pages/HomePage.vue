<template>
  <div class="m-auto flex flex-col items-center">
    <h1 class="text-4xl font-semibold mb-1">Hang → Jegyzet átalakítás</h1>
    <p class="text-lg italic text-gray-500 mb-6">Alfa verzió</p>
    <!-- Drag & Drop Zone -->
    <FileUploader @file-selected="handleFile" />
    <!-- Options -->
    <div class="mt-6 space-y-2">
      <label class="flex items-center gap-2">
        <span class="text-lg">Nyelv:</span>
        <select
          v-model="language"
          class="border rounded-md px-2 py-1 text-gray-700 focus:ring-1 focus:ring-gray-400"
        >
          <option value="hu">Magyar</option>
          <option value="en">Angol</option>
          <option value="de">Német</option>
        </select>
      </label>
      <label class="flex items-center gap-2">
        <input
          type="checkbox"
          v-model="includeTimestamps"
          class="w-4 h-4 text-black border-gray-400 rounded focus:ring-gray-500"
        />
        Időbélyegek is benne legyenek?
      </label>
    </div>
    <!-- Upload Button -->
    <button
      @click="uploadFile"
      :disabled="!selectedFile || isUploading"
      class="mt-6 block px-6 py-2 text-gray-100 font-semibold rounded-sm bg-blue-600 hover:bg-blue-700 hover:cursor-pointer transition duration-200 disabled:opacity-50 disabled:cursor-not-allowed disabled:bg-blue-600"
    >
      {{ isUploading ? 'Feldolgozás...' : 'Feltölt' }}
    </button>
    <!-- Result / Error -->
    <div v-if="downloadUrl" class="mt-4 text-center">
      <h3 class="text-lg font-semibold mb-1">Transzkripció készen!</h3>
      <a :href="downloadUrl" target="_blank" class="text-blue-600 underline"
        >Letöltés</a
      >
    </div>
    <p v-if="error" class="text-red-600 mt-2">{{ error }}</p>
  </div>
</template>

<script setup>
  import { ref, computed } from 'vue';
  import FileUploader from '../components/FileUploader.vue';

  // const isDisabled = computed(() => !selectedFile || isUploading);

  // const buttonClasses = computed(() => ({
  //   'hover:bg-blue-700': !isDisabled.value, // only hover when enabled
  //   'opacity-50 cursor-not-allowed': isDisabled.value, // disabled look
  // }));

  const selectedFile = ref(null);
  const language = ref('hu');
  const includeTimestamps = ref(true);
  const isUploading = ref(false);
  const downloadUrl = ref('');
  const error = ref('');

  function handleFile(file) {
    selectedFile.value = file;
  }

  async function uploadFile() {
    if (!selectedFile.value) return;

    isUploading.value = true;
    error.value = '';
    downloadUrl.value = '';

    try {
      const formData = new FormData();
      formData.append('file', selectedFile.value);
      formData.append('language', language.value);
      formData.append('include_timestamps', includeTimestamps.value);

      const res = await fetch('/api/audios', {
        method: 'POST',
        body: formData,
      });

      const data = await res.json();
      if (res.ok && data.download_url) {
        downloadUrl.value = `${data.download_url}`;
      } else {
        console.log(data.detail);
        throw new Error(data.detail || 'Transzkripció sikertelen');
      }
    } catch (err) {
      error.value = err.message;
    } finally {
      isUploading.value = false;
    }
  }
</script>
