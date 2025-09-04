<script setup>
import { RouterLink, RouterView } from 'vue-router'
// import HelloWorld from './components/HelloWorld.vue'
import navbar from './components/Nav.vue'
</script>

<template>
  <header>
    <navbar />

  </header>

  <RouterView />
</template>
