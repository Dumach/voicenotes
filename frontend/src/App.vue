<template>
  <AppLayout>
    <router-view
      v-slot="{ Component }"
      class="grow"
    >
      <transition
        name="fade"
        mode="out-in"
        enter-active-class="duration-300 ease-out"
        enter-from-class="transform opacity-0"
        enter-to-class="opacity-100"
        leave-active-class="duration-200 ease-in"
        leave-from-class="opacity-100"
        leave-to-class="transform opacity-0"
      >
        <component :is="Component" />
      </transition>
    </router-view>
  </AppLayout>
</template>

<script setup>
  import AppLayout from './layouts/AppLayout.vue';
</script>
