<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import AOS from 'aos'
import 'aos/dist/aos.css'
import BottomNav from '../components/Footer.vue'

const router = useRouter()
const skinConditions = ref([])
const selectedDisease = ref(null)

function goToGuide() {
  router.push('/guide')
}

function openDetails(disease) {
  selectedDisease.value = disease
}

function closeDetails() {
  selectedDisease.value = null
}

onMounted(async () => {
  try {
    const res = await fetch('/data.json')
    const data = await res.json()
    skinConditions.value = data.skinConditions || []
  } catch (err) {
    console.error('Error loading JSON:', err)
  }

  AOS.init({
    duration: 600,
    easing: 'ease-in-out',
    once: true,
  })
})
</script>

<template>
  <!-- WRAPPER to disable horizontal scroll -->
  <div class="overflow-x-hidden w-screen max-w-screen">

    <!-- Lg & Md screens -->
    <div class="hidden md:block bg-white dark:bg-gray-900 dark:text-gray-100 transition-colors">
      <div class="grid grid-cols-3">
        <!-- Left Column -->
        <div class="justify-center lg:mt-16 min-md:mt-17 overflow-x-hidden">
          <div class="flex justify-center xl:text-8xl lg:text-7xl md:text-5xl font-extrabold">
            <p class="text-[#0E67F6]">Derm</p>
            <p class="text-black dark:text-white">AI</p>
          </div>

          <div class="text-right justify-end mt-2 text-[#0E67F6] xl:text-xl xl:px-16 lg:text-lg lg:px-10 md:text-base md:px-9">
            <p>AI that cares for your skin</p>
          </div>

          <div>
            <p class="text-justify mt-10 px-20 text-black dark:text-gray-200 xl:text-xl lg:text-sm md:text-sm lg:mt-5 md:mt-3">
              Derm-AI is a research-based tool that provides preliminary insights into skin health. 
              By uploading or scanning an image, the system applies AI techniques to identify possible
              skin conditions within seconds. It is intended for awareness only and not as a substitute
              for professional medical diagnosis.
            </p>
          </div>

          <div class="justify-center flex mt-7 space-x-2 xl:text-3xl font-extrabold lg:text-xl md:text-lg">
            <span class="text-[#0E67F6]">Scan your</span>
            <span class="text-black dark:text-white">skin</span>
            <span class="text-[#0E67F6]">now!</span>
          </div>

          <div class="flex justify-center mt-10">
            <button
              @click="goToGuide"
              class="bg-[#3F86F9] hover:bg-blue-600 text-white dark:text-black dark:bg-blue-400 px-4 py-3 md:py-1 rounded-4xl border-b-4 border-[#0E12F6] transition flex items-center gap-2 xl:text-2xl lg:text-xl"
            >
              Scan My Skin
              <svg
                xmlns="http://www.w3.org/2000/svg"
                fill="none"
                viewBox="0 0 24 24"
                stroke-width="1.5"
                stroke="currentColor"
                class="xl:size-12 lg:size-8 bg-blue-600 dark:bg-blue-500 rounded-4xl p-2 md:size-8"
              >
                <path stroke-linecap="round" stroke-linejoin="round" d="M13.5 4.5 21 12m0 0-7.5 7.5M21 12H3" />
              </svg>
            </button>
          </div>

          <div class="flex justify-center items-center pt-2 lg:text-md md:text-md">
            <a href="/guide" class="text-gray-600 dark:text-gray-400 hover:text-black dark:hover:text-white">Learn How it Works</a>
          </div>
        </div>

        <!-- Right column -->
        <div class="col-span-2 flex justify-center items-center overflow-hidden">
          <img src="../assets/header.png" alt="Header" class="h-[90vh] max-w-full object-cover" />
        </div>
      </div>

      <div class="w-full h-3 bg-blue-500 mx-auto my-3 rounded-full mt-10"></div>
    </div>

    <!-- Sm screens -->
    <div class="block md:hidden bg-white dark:bg-gray-900 dark:text-gray-100 transition-colors overflow-x-hidden">
      <div class="relative flex justify-center sm:block overflow-hidden">
        <img src="../assets/header.png" alt="Header" class="max-h-[85vh] max-w-full object-cover" />

        <div class="absolute bottom-[2vh] right-[5vw] bg-white/20 dark:bg-black/30 backdrop-blur-lg rounded-2xl px-3 py-1 z-30">
          <div class="flex justify-center text-[7vw] font-extrabold">
            <p class="text-[#0E67F6]">Derm</p>
            <p class="text-black dark:text-white">AI</p>
          </div>

          <div class="text-right mt-1 font-bold text-[#0E67F6] text-[4vw]">
            <p>AI that cares for your skin</p>
          </div>

          <div class="flex justify-center items-center mt-1">
            <button
              @click="goToGuide"
              class="flex justify-center items-center gap-2 bg-[#3F86F9] text-white dark:text-black dark:bg-blue-400 font-semibold py-1 rounded-4xl border-b-4 border-[#0E12F6] hover:bg-blue-600 w-[35vw] transition"
            >
              <span class="text-center text-[3vw]">Scan My Skin</span>
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5"
                stroke="currentColor" class="bg-blue-600 dark:bg-blue-500 rounded-4xl p-2 size-[8vw]">
                <path stroke-linecap="round" stroke-linejoin="round" d="M13.5 4.5 21 12m0 0-7.5 7.5M21 12H3" />
              </svg>
            </button>
          </div>

          <div class="flex justify-center items-center pt-2 text-[3vw]">
            <a href="/guide" class="text-gray-700 dark:text-gray-300 hover:text-black dark:hover:text-white">
              Learn How it Works
            </a>
          </div>
        </div>
      </div>

      <div class="w-full h-2 bg-blue-500 mx-auto my-3 rounded-full mt-10"></div>
    </div>

    <!-- Section Header -->
    <div class="text-center mt-[5vh] mb-10 flex justify-center">
      <h1
        class="font-bold bg-[#00296B] text-white rounded-3xl p-4 lg:text-5xl md:text-2xl max-sm:text-xl transition-colors"
      >
        Skin Diseases
      </h1>
    </div>

    <!-- Study Description -->
    <div class="flex justify-center px-4 mb-10">
      <div
        class="lg:max-w-7xl w-full lg:text-lg md:text-sm max-sm:text-sm border-2 rounded-2xl p-8 text-justify 
               bg-white dark:bg-gray-800 text-black dark:text-gray-200 transition-colors"
      >
        <p>
          The study focuses on Normal Skin, Acne, Eczema, Moles, Psoriasis, Basal Cell Carcinoma (BCC), 
          and Vitiligo—conditions that are clinically significant in dermatology...
        </p>
      </div>
    </div>

    <!-- Cards -->
    <div id="skin-container" class="px-4 md:px-10 grid gap-6 md:grid-cols-2 lg:grid-cols-3 overflow-x-hidden">
      <div
        v-for="(disease, index) in skinConditions"
        :key="disease.name"
        class="rounded-2xl shadow-cl flex flex-col hover:shadow-lg border transition-all 
               bg-white dark:bg-gray-800 border-gray-300 dark:border-gray-700 text-gray-800 dark:text-gray-100"
        :data-aos="index % 3 === 0 ? 'fade-right' : index % 3 === 1 ? 'fade-up' : 'fade-left'"
        :data-aos-delay="index * 100"
      >
        <div class="p-5 flex-1">
          <!-- ✅ Fixed: Use disease.image instead of selectedDisease.image -->
          <img v-if="disease.image" :src="disease.image" :alt="disease.name" class="rounded-xl w-full max-w-full h-64 object-cover" />
          <div v-else class="w-full h-64 bg-gray-200 dark:bg-gray-700 rounded-xl flex justify-center items-center text-gray-500">
            No Image
          </div>

          <h2 class="text-2xl font-bold mb-2 bg-gradient-to-r from-blue-600 to-blue-400 text-center text-white rounded-2xl">
            {{ disease.name }}
          </h2>

          <div class="w-full h-1 bg-blue-500 mx-auto my-3 rounded-full"></div>

          <p class="text-justify text-gray-700 dark:text-gray-300 max-sm:text-sm lg:text-lg md:text-md">
            <span class="text-blue-800 dark:text-blue-400 font-bold">Description:</span>
            {{ disease.description }}
          </p>
        </div>

        <div class="border-t border-gray-200 dark:border-gray-600 px-5 py-3 bg-gray-50 dark:bg-gray-700">
          <button class="text-blue-600 dark:text-blue-400 font-semibold hover:underline cursor-pointer"
            @click="openDetails(disease)">
            Show more
          </button>
        </div>
      </div>
    </div>

    <!-- Modal -->
    <div
      v-if="selectedDisease"
      class="fixed inset-0 bg-black/60 backdrop-blur-sm flex justify-center items-center z-50 p-4 overflow-x-hidden"
    >
      <div class="bg-white dark:bg-gray-800 text-black dark:text-gray-100 rounded-2xl max-w-3xl w-full shadow-lg overflow-y-auto max-h-[90vh] p-6 relative">
        <button
          class="absolute top-4 right-8 bg-red-500 text-white font-bold rounded-4xl px-4 hover:bg-red-600 transition"
          @click="closeDetails"
        >
          X
        </button>

        <img
          v-if="selectedDisease?.image"
          :src="selectedDisease.image"
          :alt="selectedDisease.name"
          class="rounded-xl w-full h-64 object-cover"
        />

        <div v-else class="w-full h-64 bg-gray-200 dark:bg-gray-700 rounded-xl flex justify-center items-center text-gray-500">
          No Image
        </div>

        <h2 class="text-3xl font-bold mb-4 bg-gradient-to-r from-blue-600 to-blue-400 text-center text-white rounded-2xl p-2">
          {{ selectedDisease.name }}
        </h2>

        <div class="w-full h-1 bg-blue-500 mx-auto my-3 rounded-full"></div>

        <div class="space-y-5">
          <p class="text-gray-700 dark:text-gray-300 text-justify">
            <span class="text-blue-800 dark:text-blue-400 font-bold">Description:</span>
            {{ selectedDisease.description || 'No description available.' }}
          </p>
          <p class="text-gray-700 dark:text-gray-300 text-justify">
            <span class="text-blue-800 dark:text-blue-400 font-bold">Cause:</span>
            {{ selectedDisease.cause || 'N/A' }}
          </p>
          <p class="text-gray-700 dark:text-gray-300 text-justify">
            <span class="text-blue-800 dark:text-blue-400 font-bold">Symptoms:</span>
            {{ selectedDisease.symptoms?.join(', ') || 'N/A' }}
          </p>
          <p class="text-gray-700 dark:text-gray-300 text-justify">
            <span class="text-blue-800 dark:text-blue-400 font-bold">When to Seek Help:</span>
            {{ selectedDisease.should_seek_professional || 'N/A' }}
          </p>
          <p class="text-gray-700 dark:text-gray-300 text-justify italic">
            <span class="text-blue-800 dark:text-blue-400 font-bold">Reference:</span>
            {{ selectedDisease.references || 'N/A' }}
          </p>
        </div>
      </div>
    </div>

    <bottom-nav />
  </div>
</template>

<style>
html, body {
  overflow-x: hidden !important;
}
</style>
