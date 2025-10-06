<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

function goToGuide() {
  router.push('/guide') 
}
</script>

<template>
  <!-- For Lg and Md screen only -->
  <div class="grid grid-cols-3 h-screen hidden md:grid">
    <!-- Left column -->
    <div class="justify-center lg:py-15 md:py-5">
      <div class="flex justify-center xl:text-8xl lg:text-7xl md:text-5xl font-extrabold">
        <p class=" text-[#0E67F6]">Derm</p>
        <p class="text-black">AI</p>
      </div>

<<<<<<< HEAD
      <div class="text-right justify-end mt-2 text-[#0E67F6] xl:text-xl xl:px-16 lg:text-lg lg:px-10 md:text-base md:px-9">
=======
      <div class="text-right justify-end mt-2 text-[#1E293B] xl:text-xl xl:px-16 lg:text-lg lg:px-10 md:text-base md:px-15">
>>>>>>> origin/LATO
        <p>AI that cares for your skin</p>
      </div>

      <div>
<<<<<<< HEAD
        <p class="text-justify mt-10 px-20 text-black xl:text-xl xl:px-15 lg:text-sm lg:px-10 lg:mt-5 md:text-sm md:mt-3 md:px-5">
=======
        <p class="text-justify mt-10 px-20 text-bl[#1E293B] xl:text-xl xl:px-15 lg:text-sm lg:px-10 lg:mt-5 md:text-sm md:mt-3 md:px-10">
>>>>>>> origin/LATO
          Derm-AI is a research-based tool that provides preliminary insights into skin health. By uploading or scanning an image, the system applies AI techniques to identify possible skin conditions within seconds. It is intended for awareness only and not as a substitute for professional medical diagnosis
        </p>
      </div>

      <!-- Clickable text -->
      <div class="justify-center flex mt-7 space-x-2 xl:text-3xl font-extrabold lg:text-xl lg:mt-8 md:mt-4 md:text-lg">
        <span class="text-[#0E67F6]">Scan your</span>
        <span class="text-black">skin</span>
        <span class="text-[#0E67F6]">now!</span>
      </div>

      <!-- Button -->
<<<<<<< HEAD
      <div class="flex justify-center mt-10 lg:mt-7 md:mt-4">
        <button 
          @click="goToScan"
          class="bg-[#3F86F9] text-white px-4 py-3 rounded-4xl border-b-4 border-[#0E12F6] hover:bg-blue-600 transition-colors flex items-center gap-2 xl:text-2xl lg:text-xl cursor-pointer"
        >
=======
      <div class="flex justify-center mt-10 lg:mt-7">
        <button @click="goToGuide"
          class="bg-[#3F86F9] text-white px-4 py-3 rounded-4xl border-b-4 border-[#0E12F6] hover:bg-blue-600 transition-colors flex items-center gap-2 xl:text-2xl lg:text-xl curosor-pointer">
>>>>>>> origin/LATO
          Scan My Skin
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24"
               stroke-width="1.5" stroke="currentColor"
               class="xl:size-12 lg:size-8 bg-blue-600 rounded-4xl p-2 md:size-8">
            <path stroke-linecap="round" stroke-linejoin="round"
                  d="M13.5 4.5 21 12m0 0-7.5 7.5M21 12H3" />
          </svg>
        </button>
      </div>

      <div class="flex justify-center items-center pt-2 lg:text-md md:text-md">
        <a href="/guide" class="text-gray-500 hover:text-black">
          Learn How it Works
        </a>
      </div>
    </div>

    <!-- Right column -->
    <div class="col-span-2">
      <div class="flex justify-center items-center w-full">
        <img src="../assets/header.png" alt="Header" class="max-h-screen" />
      </div>
    </div>
  </div>
</template>
