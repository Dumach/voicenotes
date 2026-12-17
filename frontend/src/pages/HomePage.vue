<template>
  <div class="m-auto flex flex-col items-center">
    <h1 class="text-4xl font-semibold mb-1">
      Hang → Jegyzet átalakítás
    </h1>
    <p class="text-lg italic text-gray-600 mb-6">
      Alfa verzió
    </p>
    <!-- Drag & Drop Zone -->
    <div class="relative">
      <FileUploader
        :disabled="isUploading"
        @file-selected="handleFile"
      />
      <div
        v-if="isUploading"
        role="status"
        aria-live="polite"
        class="absolute inset-0 rounded-xl bg-white/80 backdrop-blur-sm flex flex-col items-center justify-center gap-3"
      >
        <LoadingSpinner class="h-10 w-10 text-blue-600" />
        <p class="text-sm font-medium text-gray-700">
          Az átirat folyamatban van.
        </p>
        <p class="text-xs text-gray-500">
          Ez eltarthat néhány percig.
        </p>
      </div>
    </div>
    <!-- Options -->
    <div class="mt-6 space-y-2">
      <label class="flex items-center gap-2">
        <span class="text-lg">Nyelv:</span>
        <select
          v-model="language"
          :disabled="isUploading"
          class="border rounded-md px-2 py-1 text-gray-700 focus:ring-1 focus:ring-gray-400 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <option value="hu">Magyar</option>
          <option value="en">Angol</option>
          <option value="de">Német</option>
        </select>
      </label>
      <label class="flex items-center gap-2">
        <input
          v-model="includeTimestamps"
          type="checkbox"
          :disabled="isUploading"
          class="w-4 h-4 text-black border-gray-400 rounded focus:ring-gray-500 disabled:opacity-50 disabled:cursor-not-allowed"
        >
        Időbélyegek is benne legyenek?
      </label>
    </div>
    <!-- Upload Button -->
    <button
      :disabled="!selectedFile || isUploading"
      class="mt-6 block px-6 py-2 text-white font-semibold rounded-sm bg-blue-600 hover:bg-blue-700 hover:cursor-pointer transition duration-200 disabled:opacity-50 disabled:cursor-not-allowed disabled:text-white disabled:bg-blue-600"
      @click="uploadFile"
    >
      {{ isUploading ? 'Feldolgozás...' : 'Feltölt' }}
    </button>
    <!-- Result / Error -->
    <div
      v-if="downloadUrl"
      role="status"
      class="mt-4 text-center"
    >
      <h3 class="text-lg font-semibold mb-1">
        Átirat készen!
      </h3>
      <a
        :href="downloadUrl"
        target="_blank"
        class="text-blue-600 underline"
      >Letöltés</a>
    </div>
    <p
      v-if="error"
      role="alert"
      class="text-red-600 mt-2"
    >
      {{ error }}
    </p>
  </div>
</template>

<script setup>
  import { ref, computed } from 'vue';
  import FileUploader from '../components/FileUploader.vue';
  import LoadingSpinner from '../components/LoadingSpinner.vue';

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

      const res = await fetch('/api/v1/audio', {
        method: 'POST',
        body: formData,
      });

      const data = await res.json();
      if (res.ok && data.download_url) {
        downloadUrl.value = `${data.download_url}`;
      } else {
        console.log(data.detail);
        throw new Error(data.detail || 'Átirat készítése sikertelen');
      }
    } catch (err) {
      error.value = err.message;
    } finally {
      isUploading.value = false;
    }
  }
</script>
