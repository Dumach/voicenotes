<template>
  <h1>Hang -> Jegyzet átalakítás</h1>
  <div>
    <h2>Audió fájl feltöltése</h2>
    <form @submit.prevent="uploadFile">
      <input type="file" accept="audio/*" @change="onFileChange" />
      <button type="submit" :disabled="!selectedFile || isUploading">
        {{ isUploading ? 'Feltöltés alatt...' : 'Feltölt' }}
      </button>
    </form>

    <p v-if="message">{{ message }}</p>

    <div v-if="transcription" class="result">
      <h3>Transcription</h3>
      <pre>{{ transcription }}</pre>
    </div>
  </div>
</template>

<script setup>
  import { ref } from 'vue';

  const selectedFile = ref(null);
  const isUploading = ref(false);
  const message = ref('');
  const transcription = ref('');

  function onFileChange(event) {
    const file = event.target.files[0];
    selectedFile.value = file || null;
  }

  async function uploadFile() {
    if (!selectedFile.value) return;

    isUploading.value = true;
    message.value = '';

    try {
      const formData = new FormData();
      formData.append('file', selectedFile.value);

      const res = await fetch('http://127.0.0.1:8000/upload-audio', {
        method: 'POST',
        body: formData,
      });

      if (!res.ok) throw new Error('Feltöltés meghiusult');
      const data = await res.json();
      message.value = `✅ Uploaded successfully: ${data.filename}`;
      transcription.value = data.transcription;
    } catch (err) {
      console.error(err);
      message.value = '❌ Upload failed';
    } finally {
      isUploading.value = false;
    }
  }
</script>
