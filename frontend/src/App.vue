<template>
  <div class="min-h-screen bg-gray-100 flex flex-col items-center justify-center text-gray-800">
    <h1 class="text-4xl font-semibold mb-1">Hang → Jegyzet átalakítás</h1>
    <p class="text-lg italic text-gray-500 mb-6">Alfa verzió</p>

    <!-- Drag & Drop Zone -->
    <div
      class="relative w-80 h-40 border-2 border-dashed border-gray-400 rounded-xl flex flex-col items-center justify-center bg-white hover:border-gray-600 transition cursor-pointer"
      @dragover.prevent="dragging = true"
      @dragleave.prevent="dragging = false"
      @drop.prevent="handleDrop"
      @click="openFilePicker"
      :class="{ 'border-gray-700 bg-gray-50': dragging }"
    >
      <div class="text-center">
        <svg xmlns="http://www.w3.org/2000/svg" class="h-10 w-10 mx-auto mb-2 text-gray-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M7 16V4m0 0l-4 4m4-4l4 4M17 8v12m0 0l4-4m-4 4l-4-4"/>
        </svg>
        <p class="text-sm font-medium">
          <span v-if="selectedFile">{{ selectedFile.name }}</span>
          <span v-else>Válasszon ki vagy húzzon ide egy fájlt</span>
        </p>
      </div>
      <input ref="fileInput" type="file" accept="audio/*" class="hidden" @change="onFileChange" />
    </div>

    <!-- Options -->
    <div class="mt-6 space-y-2">
      <label class="flex items-center gap-2">
        <span class="text-lg">Nyelv:</span>
        <select v-model="language" class="border rounded-md px-2 py-1 text-gray-700 focus:ring-1 focus:ring-gray-400">
          <option value="Hungarian">Magyar</option>
          <option value="English">Angol</option>
          <option value="German">Német</option>
        </select>
      </label>

      <label class="flex items-center gap-2">
        <input type="checkbox" v-model="includeTimestamps" class="w-4 h-4 text-black border-gray-400 rounded focus:ring-gray-500" />
        Időbélyegek is benne legyenek?
      </label>
    </div>

    <!-- Upload Button -->
    <button
      @click="uploadFile"
      :disabled="!selectedFile || isUploading"
      class="mt-6 bg-yellow-200 hover:bg-yellow-300 text-gray-800 font-semibold px-6 py-2 rounded-lg transition disabled:opacity-50"
    >
      {{ isUploading ? "Feldolgozás..." : "Feltölt" }}
    </button>

    <!-- Result / Error -->
    <div v-if="downloadUrl" class="mt-4 text-center">
      <h3 class="text-lg font-semibold mb-1">Transzkripció készen!</h3>
      <a :href="downloadUrl" target="_blank" class="text-blue-600 underline">Letöltés</a>
    </div>

    <p v-if="error" class="text-red-600 mt-2">{{ error }}</p>
  </div>
</template>

<script setup>
import { ref } from "vue";

const selectedFile = ref(null);
const language = ref("Hungarian");
const includeTimestamps = ref(true);
const isUploading = ref(false);
const downloadUrl = ref("");
const error = ref("");
const dragging = ref(false);
const fileInput = ref(null);

function onFileChange(e) {
  selectedFile.value = e.target.files[0] || null;
}

function openFilePicker() {
  fileInput.value.click();
}

function handleDrop(e) {
  dragging.value = false;
  if (e.dataTransfer.files.length > 0) {
    selectedFile.value = e.dataTransfer.files[0];
  }
}

async function uploadFile() {
  if (!selectedFile.value) return;

  isUploading.value = true;
  error.value = "";
  downloadUrl.value = "";

  try {
    const formData = new FormData();
    formData.append("file", selectedFile.value);
    formData.append("language", language.value);
    formData.append("include_timestamps", includeTimestamps.value);

    const res = await fetch("http://127.0.0.1:8000/upload-audio", {
      method: "POST",
      body: formData,
    });

    const data = await res.json();
    if (res.ok && data.download_url) {
      downloadUrl.value = `http://127.0.0.1:8000${data.download_url}`;
    } else {
      throw new Error(data.error || "Transzkripció sikertelen");
    }
  } catch (err) {
    error.value = err.message;
  } finally {
    isUploading.value = false;
  }
}
</script>
