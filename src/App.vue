<script setup>
import { RouterView } from 'vue-router'
import navbar from './components/Nav.vue'
initDarkMode(); // ✅ load saved theme on refresh

</script>

<template>
  <div class="flex flex-col min-h-screen">
    <!-- Navbar always visible -->
    <navbar />

    <!-- Main content -->
    <main class="flex-1">
      <RouterView />
    </main>
  </div>
</template>
