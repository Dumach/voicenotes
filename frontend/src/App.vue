<template>
  <h1>Hang -> Jegyzet átalakítás</h1>
  <div class="upload-container">
    <h2>Audió fájl feltöltése</h2>
    <form @submit.prevent="uploadFile">
      <input type="file" accept="audio/*" @change="onFileChange" />

      <label for="language">
        Nyelv:
        <select name="language" id="">
          <option value="Hungarian">Magyar</option>
          <option value="English">Angol</option>
          <option value="German">Német</option>
        </select>
      </label>

      <label for="includeTimestamps">
        <input type="checkbox" name="includeTimestamps" v-model="includeTimestamps" />
        Időbélyegek is benne legyenek?
      </label>

      <button type="submit" :disabled="!selectedFile || isUploading">
        {{ isUploading ? 'Feltöltés alatt...' : 'Feltölt' }}
      </button>
    </form>

    <div v-if="downloadUrl" class="result">
      <h3>Kész!</h3>
      <a :href="downloadUrl" target="_blank" download>Letöltés a számítógépre</a>
    </div>

    <p v-if="error" class="error">{{ error }}</p>
  </div>
</template>

<script setup>
  import { ref } from 'vue';

  // Form controls
  const selectedFile = ref(null);
  const isUploading = ref(false);
  
  // Form data
  const language = ref("Hungarian")
  const includeTimestamps = ref(false)
  const downloadUrl = ref(null)
  const error = ref("")
  
  // const message = ref('');
  // const transcription = ref('');

  function onFileChange(event) {
    selectedFile.value = event.target.files[0] || null
  }

  async function uploadFile() {
    if (!selectedFile.value) return;

    isUploading.value = true;
    // message.value = '';
    error.value = ""
    downloadUrl.value = ""

    try {
      const formData = new FormData();
      formData.append('file', selectedFile.value);
      formData.append("language", language.value)
      formData.append("include_timestamps", includeTimestamps.value)

      const res = await fetch('http://127.0.0.1:8000/upload-audio', {
        method: 'POST',
        body: formData,
      });      

      const data = await res.json();

      if (res.ok && data.downloadUrl){
        downloadUrl.value = `http://127.0.0.1:8000${data.downloadUrl}`
      }
      else{
        throw new Error(data.error || "Átírás meghiusúlt")
      }

    } catch (err) {
      console.error(err);
      error.value = err.message
    } finally {
      isUploading.value = false;
    }
  }
</script>
