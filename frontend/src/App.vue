<template>
  <div class="bg-slate-200 h-screen text-center">
    <div class="flex flex-col p-12 gap-4">
      <h1 class="text-4xl font-mono">Hang -> Jegyzet átalakítás</h1>
      <h2 class="text-2xl text-amber-400 italic">Alfa verzió</h2>
      <form @submit.prevent="uploadFile">
        <div class="flex items-center gap-4">
          <label
            class="w-64 flex flex-col items-center px-4 py-6 bg-white text-blue rounded-lg shadow-lg tracking-wide uppercase border cursor-pointer"
          >
            <svg
              class="w-8 h-8"
              fill="currentColor"
              xmlns="http://www.w3.org/2000/svg"
              viewBox="0 0 20 20"
            >
              <path
                d="M16.88 9.1A4 4 0 0 1 16 17H5a5 5 0 0 1-1-9.9V7a3 3 0 0 1 4.52-2.59A4.98 4.98 0 0 1 17 8c0 .38-.04.74-.12 1.1zM11 11h3l-4-4-4 4h3v3h2v-3z"
              />
            </svg>

            <span v-if="selectedFile.value">{{ selectedFile.value }}</span>
            <span v-else class="mt-2 text-base leading-normal">Válasszon ki egy fájlt</span>
            
            <input @change="onFileChange" type="file" class="hidden" />
          </label>

          <div class="flex flex-col space-y-2">
            <label for="language">
              Nyelv:
              <select
                class="cursor-pointer px-2 py-1 bg-white rounded-lg border"
                name="language"
                id=""
              >
                <option value="Hungarian">Magyar</option>
                <option value="English">Angol</option>
                <option value="German">Német</option>
              </select>
            </label>

            <label for="includeTimestamps">
              Időbélyegek is benne legyenek?
              <input
                class="cursor-pointer p-2"
                type="checkbox"
                name="includeTimestamps"
                v-model="includeTimestamps"
              />
            </label>
          </div>
        </div>
        <button
          class="mt-8 cursor-pointer px-20 py-2 border rounded-lg bg-amber-200 hover:bg-white hover:text-amber-800 duration-150"
          type="submit"
          :disabled="!selectedFile || isUploading"
        >
          {{ isUploading ? 'Feltöltés alatt...' : 'Feltölt' }}
        </button>
      </form>

      <div v-if="download_url" class="result">
        <h3>Kész!</h3>
        <a :href="download_url" target="_blank" download
          >Letöltés a számítógépre</a
        >
      </div>

      <p v-if="error" class="error">{{ error }}</p>
    </div>
  </div>
</template>

<script setup>
  import { ref } from 'vue';

  // Form controls
  const selectedFile = ref(null);
  const isUploading = ref(false);

  // Form data
  const language = ref('Hungarian');
  const includeTimestamps = ref(false);
  const download_url = ref(null);
  const error = ref('');

  function onFileChange(event) {
    selectedFile.value = event.target.files[0] || null;
  }

  async function uploadFile() {
    if (!selectedFile.value) return;

    isUploading.value = true;
    error.value = '';
    download_url.value = '';

    try {
      const formData = new FormData();
      formData.append('file', selectedFile.value);
      formData.append('language', language.value);
      formData.append('include_timestamps', includeTimestamps.value);

      const res = await fetch('http://127.0.0.1:8000/upload-audio', {
        method: 'POST',
        body: formData,
      });

      const data = await res.json();

      if (res.ok && data.download_url) {
        download_url.value = `http://127.0.0.1:8000${data.download_url}`;
      } else {
        throw new Error(data.error || 'Átírás meghiusúlt');
      }
    } catch (err) {
      console.error(err);
      error.value = err.message;
    } finally {
      isUploading.value = false;
    }
  }
</script>
