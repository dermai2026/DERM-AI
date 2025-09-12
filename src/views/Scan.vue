<template>
  <div
    class="flex flex-col items-center justify-start min-h-[90vh] pt-5 bg-gradient-to-b from-white to-blue-50"
  >
    <!-- Logo with animation -->
    <transition name="fade-slide" appear>
      <div v-if="showLogo" class="w-full max-w-[500px] mb-4 text-left">
        <span
          class="text-3xl font-extrabold text-[#0e67f6] drop-shadow-sm border-b-4 border-[#0e67f6] pr-1"
        >
          Derm
        </span>
        <span class="text-3xl font-extrabold text-black drop-shadow-sm">AI</span>
      </div>
    </transition>

    <!-- Scanner Card with animated entrance -->
    <transition name="fade-slide" appear>
      <div
        v-if="showCard"
        class="w-[500px] bg-white/70 backdrop-blur-md rounded-2xl shadow-2xl flex flex-col items-center p-8 space-y-6 border border-white/40"
      >
        <!-- Title -->
        <div class="text-center">
          <h2 class="text-2xl font-extrabold text-gray-900 tracking-wide">
            AI-Powered Skin Analysis
          </h2>
          <p class="text-sm text-gray-600">
            Use your camera or upload an image to begin
          </p>
        </div>

        <!-- Buttons Row -->
        <div class="flex w-full space-x-3">
          <!-- Start Camera -->
          <button
            class="flex-1 flex items-center justify-center space-x-2 py-2 bg-gradient-to-r from-[#0e67f6] to-indigo-600 text-white rounded-full shadow-md hover:scale-105 hover:shadow-blue-400/50 transition"
          >
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor" class="w-5 h-5">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M3 7h2l2-3h10l2 3h2a1 1 0 011 1v11a1 1 0 01-1 1H3a1 1 0 01-1-1V8a1 1 0 011-1z" />
              <circle cx="12" cy="13" r="4" stroke="currentColor" stroke-width="2"/>
            </svg>
            <span>Start Camera</span>
          </button>

          <!-- Stop Camera -->
          <button
            class="flex-1 flex items-center justify-center space-x-2 py-2 bg-gray-200 text-gray-700 rounded-full shadow-md hover:scale-105 hover:shadow-gray-400/40 hover:bg-gray-300 transition"
          >
            <svg xmlns="http://www.w3.org/2000/svg" fill="currentColor" viewBox="0 0 24 24" class="w-5 h-5">
              <rect x="6" y="6" width="12" height="12" rx="2" />
            </svg>
            <span>Stop Camera</span>
          </button>

          <!-- Upload File -->
          <label
            for="fileInput"
            class="flex-1 flex items-center justify-center space-x-2 py-2 bg-gradient-to-r from-[#0e67f6] to-indigo-600 text-white rounded-full shadow-md cursor-pointer hover:scale-105 hover:shadow-blue-400/50 transition"
          >
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor" class="w-5 h-5">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M4 16v2a2 2 0 002 2h12a2 2 0 002-2v-2M12 12V4m0 0l-4 4m4-4l4 4" />
            </svg>
            <span>Choose File</span>
          </label>
          <input type="file" id="fileInput" class="hidden" />
        </div>

        <!-- Camera Placeholder with pulse -->
        <div
          class="w-[320px] h-[320px] flex items-center justify-center bg-gradient-to-br from-gray-100 to-gray-200 border-2 border-dashed border-gray-300 rounded-xl shadow-inner relative animate-pulse-slow"
        >
          <!-- Watermark -->
          <span class="absolute top-2 text-xs text-gray-400 italic">📷 Ready</span>

          <!-- Silhouette Icon -->
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"
            class="w-28 h-28 text-gray-400">
            <path fill-rule="evenodd"
              d="M12 2.25c-2.9 0-5.25 2.35-5.25 5.25S9.1 12.75 12 12.75s5.25-2.35 5.25-5.25S14.9 2.25 12 2.25Zm0 12c-4.14 0-7.5 2.52-7.5 5.63 0 .62.5 1.12 1.12 1.12h12.76c.62 0 1.12-.5 1.12-1.12 0-3.11-3.36-5.63-7.5-5.63Z"
              clip-rule="evenodd" />
          </svg>
        </div>

        <!-- Predict Button -->
        <button
          class="w-2/3 py-3 bg-gradient-to-r from-[#0e67f6] to-indigo-600 text-white font-semibold rounded-full shadow-lg hover:scale-110 hover:shadow-blue-500/50 hover:from-blue-700 hover:to-indigo-700 transition flex items-center justify-center space-x-2 animate-bounce-slow"
        >
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor"
            class="w-5 h-5">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M13 16h-1v-4h-1m1-4h.01M12 9h.01M21 12c0 4.97-4.03 9-9 9s-9-4.03-9-9 4.03-9 9-9 9 4.03 9 9z" />
          </svg>
          <span>Predict Image</span>
        </button>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue"

const showLogo = ref(false)
const showCard = ref(false)

onMounted(() => {
  setTimeout(() => {
    showLogo.value = true
  }, 300)

  setTimeout(() => {
    showCard.value = true
  }, 300) // card animates slightly after logo
})
</script>

<style scoped>
html,
body,
#app {
  margin: 0;
  height: 100vh;
}

/* Match Guide.vue entrance */
.fade-slide-enter-active {
  transition: all 0.6s ease;
}
.fade-slide-enter-from {
  opacity: 0;
  transform: translateY(20px);
}

/* Slow pulse effect */
@keyframes pulse-slow {
  0%,
  100% {
    border-color: #d1d5db;
  }
  50% {
    border-color: #0e67f6;
  }
}
.animate-pulse-slow {
  animation: pulse-slow 3s infinite;
}

/* Gentle bounce for CTA */
@keyframes bounce-slow {
  0%,
  100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-3px);
  }
}
.animate-bounce-slow {
  animation: bounce-slow 2.5s infinite;
}
</style>
