<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
const isOpen = ref(false)
const toggleMenu = () => {
  isOpen.value = !isOpen.value
}
const navLinks = [
  { name: 'Home', href: '/' },
  { name: 'Scan', href: '/scan' },
  { name: 'Guide', href: '/guide' },
  { name: 'About Us', href: '/about' },
  { name: 'Register', href: '/register' },
  { name: 'Login', href: '/login' },
]
const handleResize = () => {
  if (window.innerWidth >= 640) {
    isOpen.value = false
  }
}
onMounted(() => {
  window.addEventListener('resize', handleResize)
  handleResize()
})
onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
})
</script>
<template>
  <!-- For md to 2xl screen -->
  <div class="bg-[#00296B] sticky px-5 flex items-center max-sm:hidden opacity-90">
    <img
      src="../assets/Logo_4png-removebg-preview.png"
      alt="DermAI"
      class="h-10 sm:h-12 md:h-15 lg:h-20 xl:h-25 w-auto object-contain select-none"
    />
    <div class="flex space-x-10 ml-auto text-sm sm:text-base md:text-lg lg:text-xl xl:text-2xl p-3">
      <RouterLink
        v-for="link in navLinks"
        :key="link.name"
        :to="link.href"
        class="text-white hover:text-gray-400 underline-offset-4 hover:underline transition-colors font-sans font-medium xl:text-lg md:text-base"
      >
        {{ link.name }}
      </RouterLink>
    </div>
  </div>
  <!-- For small screen -->
  <div class="bg-[#00296B] sticky top-0 max-sm:flex justify-between items-center px-5 hidden opacity-90">
    <img
      src="../assets/Logo_4png-removebg-preview.png"
      alt="DermAI"
      class="h-25"
    />
    <button
      @click="toggleMenu"
      class="sm:hidden text-white text-3xl focus:outline-none"
    >
      ☰
    </button>
  </div>
  <!-- side-nav -->
  <div
    class="fixed top-0 left-0 w-full h-full bg-[#00296b] text-white transform transition-transform duration-300 z-50 sm:hidden flex flex-col"
    :class="{ 'translate-y-0': isOpen, '-translate-y-full': !isOpen }"
  >
    <nav class="flex flex-col space-y-7 p-4 items-center py-6">
      <div class="flex text-3xl space-x-2 font-bold font-sans">
        <p class="text-[#0064ef]">Scan your</p>
        <p>skin</p> 
        <p class="text-[#0067F6]">now!</p>
      </div>
      <RouterLink
        v-for="navLink in navLinks"
        :key="navLink.name"
        :to="navLink.href"
        class="text-lg font-semibold border-2 border-white rounded-full px-4 py-1.5 text-center hover:bg-white hover:text-black transition-colors w-35"
        @click="toggleMenu"
      >
        {{ navLink.name }}
      </RouterLink>
    </nav>
    <div class="max-sm:w-70 max-sm:h-fit bg-white/10 rounded-lg shadow-[0_10px_5px_rgba(0,0,0,0.25)] flex mx-auto">
      <svg
        xmlns="http://www.w3.org/2000/svg"
        viewBox="0 0 24 24"
        fill="currentColor"
        class="w-7 h-10 text-red-500 flex-shrink-0 relative max-sm:-left-3 max-sm:bottom-4"
      >
        <path
          fill-rule="evenodd"
          d="M2.25 12c0-5.385 4.365-9.75 9.75-9.75s9.75 4.365 9.75 9.75-4.365 9.75-9.75 9.75S2.25 17.385 2.25 12ZM12 8.25a.75.75 0 0 1 .75.75v3.75a.75.75 0 0 1-1.5 0V9a.75.75 0 0 1 .75-.75Zm0 8.25a.75.75 0 1 0 0-1.5.75.75 0 0 0 0 1.5Z"
          clip-rule="evenodd"
        />
      </svg>
      <p class="text-left text-sm">
        <span class="text-red-500 font-bold">DISCLAIMER</span>: This app is designed to assist in identifying possible skin conditions but is not a substitute for professional medical advice, diagnosis, or treatment. Always consult a qualified healthcare provider for medical concerns.
      </p>
    </div>
    <button
      v-if="isOpen"
      @click="toggleMenu"
      class="mt-5 bg-[#0E67F6]/30 h-15 flex items-center justify-center"
    >
      <svg
        xmlns="http://www.w3.org/2000/svg"
        fill="none"
        viewBox="0 0 24 24"
        stroke-width="1.5"
        stroke="currentColor"
        class="w-7 h-7 text-white"
      >
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          d="m4.5 18.75 7.5-7.5 7.5 7.5"
        />
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          d="m4.5 12.75 7.5-7.5 7.5 7.5"
        />
      </svg>
    </button>
  </div>
</template>
