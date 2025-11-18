<template>
  <footer class="w-screen px-8 py-4 min-h-16 md:flex md:items-center md:justify-between bg-stone-900 text-gray-300 ">
    <span class="text-sm text-body sm:text-center">© {{ year }}
      <a
        href=""
        class="hover:underline"
      >Nagy Alex</a>.
      All Rights Reserved.
    </span>
    <ul
      class="flex flex-wrap items-center mt-3 text-sm font-medium text-body sm:mt-0"
    >
      <li>
        <a
          href="#"
          class="hover:underline hover:text-gray-100 me-4 md:me-6"
        >About</a>
      </li>
      <li>
        <a
          href="#"
          class="hover:underline hover:text-gray-100 me-4 md:me-6"
        >Privacy Policy</a>
      </li>
      <li>
        <a
          href="#"
          class="hover:underline hover:text-gray-100 me-4 md:me-6"
        >Licensing</a>
      </li>
      <li>
        <a
          href="#"
          class="hover:underline hover:text-gray-100"
        >Contact</a>
      </li>
    </ul>
  </footer>
</template>

<script setup>
  import { computed } from 'vue';

  const year = computed(() => {
    return new Date().getFullYear();
  });
</script>
