<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import AOS from 'aos'
import 'aos/dist/aos.css'
import BottomNav from '../components/Footer.vue'

const router = useRouter()
const skinConditions = ref([])
const selectedDisease = ref(null)
const isLoading = ref(true)
const loadError = ref(false)

function goToGuide() {
  router.push('/guide')
}

function openDetails(disease) {
  selectedDisease.value = disease
}

function closeDetails() {
  selectedDisease.value = null
}

function handleImageError(event) {
  console.error('Failed to load image:', event.target.src)
  event.target.src = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300"%3E%3Crect fill="%23e5e7eb" width="400" height="300"/%3E%3Ctext x="50%25" y="50%25" dominant-baseline="middle" text-anchor="middle" fill="%236b7280" font-family="sans-serif" font-size="18"%3EImage Not Available%3C/text%3E%3C/svg%3E'
}

onMounted(async () => {
  try {
    isLoading.value = true
    const res = await fetch('/data.json')
    if (!res.ok) {
      throw new Error(`HTTP error! status: ${res.status}`)
    }
    const data = await res.json()
    
    if (!data || !data.skinConditions || !Array.isArray(data.skinConditions)) {
      throw new Error('Invalid data structure')
    }
    
    skinConditions.value = data.skinConditions
    console.log('Loaded skin conditions:', skinConditions.value.length, 'items')
    loadError.value = false
  } catch (err) {
    console.error('Error loading JSON:', err)
    loadError.value = true
    skinConditions.value = []
  } finally {
    isLoading.value = false
  }

  AOS.init({
    duration: 600,
    easing: 'ease-in-out',
    once: true,
  })
})
</script>

<template>
  <div class="overflow-x-hidden w-full bg-gradient-to-b from-blue-50 via-white to-blue-50">

    <!-- Hero Section - Desktop & Tablet -->
    <div class="hidden md:block">
      <div class="max-w-[2000px] mx-auto px-6 lg:px-12 xl:px-20 2xl:px-32">
        <div class="grid md:grid-cols-2 gap-8 lg:gap-12 xl:gap-16 items-center min-h-[85vh] py-12">
          
          <!-- Left Column - Content -->
          <div class="space-y-6 lg:space-y-8 xl:space-y-10">
            <!-- Logo -->
            <div class="flex items-baseline gap-2 md:text-5xl lg:text-6xl xl:text-7xl 2xl:text-8xl font-extrabold">
              <h1 class="text-[#0E67F6]">Derm</h1>
              <h1 class="text-gray-900">AI</h1>
            </div>

            <!-- Tagline -->
            <p class="text-[#0E67F6] text-lg md:text-xl lg:text-2xl xl:text-3xl font-semibold">
              AI that cares for your skin
            </p>

            <!-- Description -->
            <div class="max-w-2xl">
              <p class="text-gray-700 text-base lg:text-lg xl:text-xl leading-relaxed text-justify">
                Derm-AI is a research-based tool that provides preliminary insights into skin health. 
                By uploading or scanning an image, the system applies AI techniques to identify possible
                skin conditions within seconds. It is intended for awareness only and not as a substitute
                for professional medical diagnosis.
              </p>
            </div>

            <!-- CTA Section -->
            <div class="space-y-4 pt-4">
              <div class="flex items-baseline gap-2 text-2xl lg:text-3xl xl:text-4xl font-bold">
                <span class="text-[#0E67F6]">Scan your</span>
                <span class="text-gray-900">skin</span>
                <span class="text-[#0E67F6]">now!</span>
              </div>

              <button
                @click="goToGuide"
                class="group bg-gradient-to-r from-[#3F86F9] to-[#0E67F6] hover:from-[#0E67F6] hover:to-[#3F86F9] 
                       text-white px-6 lg:px-8 py-3 lg:py-4 rounded-2xl shadow-lg hover:shadow-xl
                       transition-all duration-300 transform hover:scale-105 flex items-center gap-3 
                       text-lg lg:text-xl xl:text-2xl font-bold"
              >
                Scan My Skin
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke-width="2"
                  stroke="currentColor"
                  class="w-8 h-8 lg:w-10 lg:h-10 xl:w-12 xl:h-12 bg-white/20 rounded-xl p-2 
                         group-hover:translate-x-1 transition-transform"
                >
                  <path stroke-linecap="round" stroke-linejoin="round" d="M13.5 4.5 21 12m0 0-7.5 7.5M21 12H3" />
                </svg>
              </button>

              <div class="pt-2">
                <a 
                  href="/guide" 
                  class="text-gray-600 hover:text-[#0E67F6] text-sm lg:text-base xl:text-lg 
                         font-medium transition-colors inline-flex items-center gap-2 group"
                >
                  Learn How it Works
                  <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" 
                       stroke="currentColor" class="w-4 h-4 group-hover:translate-x-1 transition-transform">
                    <path stroke-linecap="round" stroke-linejoin="round" d="m8.25 4.5 7.5 7.5-7.5 7.5" />
                  </svg>
                </a>
              </div>
            </div>
          </div>

          <!-- Right Column - Image -->
          <div class="flex justify-center items-center">
            <img 
              src="../assets/header.png" 
              alt="DermAI Skin Analysis" 
              class="w-full max-w-3xl h-auto object-contain drop-shadow-2xl rounded-3xl"
            />
          </div>
        </div>
      </div>

      <!-- Divider -->
      <div class="max-w-7xl mx-auto px-6">
        <div class="h-1 bg-gradient-to-r from-transparent via-blue-500 to-transparent rounded-full"></div>
      </div>
    </div>

    <!-- Hero Section - Mobile -->
    <div class="block md:hidden relative">
      <div class="relative overflow-hidden">
        <img 
          src="../assets/header.png" 
          alt="DermAI Header" 
          class="w-full h-auto max-h-[85vh] object-cover"
        />
        
        <!-- Overlay Content Box -->
        <div class="absolute bottom-8 right-6 bg-white/20 backdrop-blur-lg rounded-2xl px-4 py-3 shadow-2xl z-30 max-w-[45%]">
          <!-- Logo -->
          <div class="flex justify-center items-baseline gap-1.5 text-[7vw] font-extrabold mb-1">
            <h1 class="text-[#0E67F6]">Derm</h1>
            <h1 class="text-gray-900">AI</h1>
          </div>

          <!-- Tagline -->
          <p class="text-right text-[#0E67F6] text-[4vw] font-bold mb-2">
            AI that cares for your skin
          </p>

          <!-- CTA Button -->
          <button
            @click="goToGuide"
            class="w-full bg-[#3F86F9] hover:bg-blue-600 text-white font-semibold 
                   py-1.5 rounded-xl border-b-4 border-[#0E12F6] shadow-lg transition-all
                   flex items-center justify-center gap-2 text-[3vw]"
          >
            Scan My Skin
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5"
                 stroke="currentColor" class="bg-blue-600 rounded-xl p-1.5 w-[8vw] h-[8vw]">
              <path stroke-linecap="round" stroke-linejoin="round" d="M13.5 4.5 21 12m0 0-7.5 7.5M21 12H3" />
            </svg>
          </button>

          <!-- Learn More Link -->
          <div class="text-center mt-2">
            <a href="/guide" class="text-gray-700 hover:text-black text-[3vw] font-medium transition-colors">
              Learn How it Works
            </a>
          </div>
        </div>
      </div>

      <!-- Divider -->
      <div class="px-4 my-6">
        <div class="h-0.5 bg-blue-500 rounded-full"></div>
      </div>
    </div>

    <!-- Skin Diseases Section -->
    <div class="max-w-[2000px] mx-auto px-6 lg:px-12 xl:px-20 2xl:px-32 py-16 lg:py-20 xl:py-24">
      
      <!-- Section Header -->
      <div class="text-center mb-12 lg:mb-16">
        <h2 class="inline-block bg-gradient-to-r from-[#00296B] to-[#0E67F6] text-white 
                   rounded-3xl px-8 py-4 lg:px-12 lg:py-5 
                   text-2xl lg:text-4xl xl:text-5xl font-bold shadow-lg">
          Skin Diseases
        </h2>
      </div>

      <!-- Study Description -->
      <div class="max-w-5xl mx-auto mb-12 lg:mb-16">
        <div class="bg-white rounded-3xl shadow-lg border border-gray-200 p-6 lg:p-8 xl:p-10">
          <p class="text-gray-700 text-base lg:text-lg xl:text-xl leading-relaxed text-justify">
            The study focuses on Normal Skin, Acne, Eczema, Moles, Psoriasis, Basal Cell Carcinoma (BCC), 
            and Vitiligo—conditions that are clinically significant in dermatology. These conditions represent 
            a range of severity and prevalence, making them ideal for research in AI-based skin analysis.
          </p>
        </div>
      </div>

      <!-- Disease Cards Grid -->
      <div v-if="isLoading" class="text-center py-20">
        <div class="inline-block animate-spin rounded-full h-16 w-16 border-b-4 border-[#0E67F6]"></div>
        <p class="mt-4 text-gray-600 text-lg">Loading skin conditions...</p>
      </div>

      <div v-else-if="loadError" class="text-center py-20">
        <div class="bg-red-50 border-2 border-red-200 rounded-3xl p-8 max-w-2xl mx-auto">
          <svg xmlns="http://www.w3.org/2000/svg" class="h-16 w-16 text-red-500 mx-auto mb-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
          </svg>
          <h3 class="text-xl font-bold text-red-800 mb-2">Failed to Load Data</h3>
          <p class="text-red-600">Unable to load skin conditions. Please refresh the page or check your connection.</p>
        </div>
      </div>

      <div v-else-if="skinConditions.length === 0" class="text-center py-20">
        <p class="text-gray-600 text-lg">No skin conditions data available.</p>
      </div>

      <div v-else class="grid gap-6 lg:gap-8 xl:gap-10 grid-cols-1 md:grid-cols-3 2xl:grid-cols-3">
        <div
          v-for="(disease, index) in skinConditions"
          :key="disease.name"
          class="bg-white rounded-3xl shadow-md hover:shadow-xl border border-gray-200 
                 transition-all duration-300 hover:-translate-y-2 flex flex-col overflow-hidden group"
          :data-aos="index % 3 === 0 ? 'fade-right' : index % 3 === 1 ? 'fade-up' : 'fade-left'"
          :data-aos-delay="index * 100"
        >
          <!-- Image -->
          <div class="relative overflow-hidden h-56 lg:h-64 xl:h-72 bg-gray-100">
            <img 
              :src="disease.image" 
              :alt="disease.name"
              class="w-full h-full object-cover group-hover:scale-110 transition-transform duration-500"
              @error="handleImageError"
              loading="lazy"
            />
            <div class="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent opacity-0 
                        group-hover:opacity-100 transition-opacity"></div>
          </div>

          <!-- Content -->
          <div class="p-5 lg:p-6 flex-1 flex flex-col">
            <h3 class="text-xl lg:text-2xl font-bold text-center mb-3 bg-gradient-to-r from-[#0E67F6] to-[#3F86F9] 
                       text-white py-2 rounded-2xl">
              {{ disease.name }}
            </h3>

            <div class="h-0.5 bg-gradient-to-r from-transparent via-blue-400 to-transparent mb-4"></div>

            <p class="text-gray-700 text-sm lg:text-base text-justify flex-1 leading-relaxed">
              <span class="font-bold text-[#0E67F6]">Description:</span>
              {{ disease.description }}
            </p>
          </div>

          <!-- Footer -->
          <div class="border-t border-gray-200 px-5 lg:px-6 py-4 bg-gray-50">
            <button 
              class="text-[#0E67F6] font-semibold hover:text-[#0E12F6] transition-colors 
                     inline-flex items-center gap-2 group/btn text-sm lg:text-base"
              @click="openDetails(disease)"
            >
              Show more
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" 
                   stroke="currentColor" class="w-4 h-4 group-hover/btn:translate-x-1 transition-transform">
                <path stroke-linecap="round" stroke-linejoin="round" d="m8.25 4.5 7.5 7.5-7.5 7.5" />
              </svg>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Disease Details Modal -->
    <div
      v-if="selectedDisease"
      class="fixed inset-0 bg-black/70 backdrop-blur-sm flex justify-center items-center z-50 p-4"
      @click.self="closeDetails"
    >
      <div class="bg-white rounded-3xl max-w-4xl w-full shadow-2xl overflow-hidden max-h-[90vh] flex flex-col">
        
        <!-- Modal Header -->
        <div class="relative h-56 lg:h-72 overflow-hidden bg-gray-100">
          <img 
            :src="selectedDisease.image" 
            :alt="selectedDisease.name" 
            class="w-full h-full object-cover"
            @error="handleImageError"
            loading="lazy"
          />
          <div class="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent"></div>
          
          <!-- Close Button -->
          <button
            class="absolute top-4 right-4 bg-red-500 hover:bg-red-600 text-white 
                   rounded-full p-2 transition-all duration-200 hover:scale-110 shadow-lg"
            @click="closeDetails"
          >
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2.5" 
                 stroke="currentColor" class="w-6 h-6">
              <path stroke-linecap="round" stroke-linejoin="round" d="M6 18 18 6M6 6l12 12" />
            </svg>
          </button>

          <!-- Title Overlay -->
          <div class="absolute bottom-0 left-0 right-0 p-6">
            <h2 class="text-3xl lg:text-4xl font-bold text-white drop-shadow-lg">
              {{ selectedDisease.name }}
            </h2>
          </div>
        </div>

        <!-- Modal Content -->
        <div class="overflow-y-auto p-6 lg:p-8 space-y-6">
          <div class="h-0.5 bg-gradient-to-r from-transparent via-blue-400 to-transparent"></div>

          <div class="space-y-5 text-gray-700">
            <div>
              <p class="text-base lg:text-lg leading-relaxed text-justify">
                <span class="font-bold text-[#0E67F6] text-lg">Description:</span><br />
                {{ selectedDisease.description }}
              </p>
            </div>

            <div>
              <p class="text-base lg:text-lg leading-relaxed text-justify">
                <span class="font-bold text-[#0E67F6] text-lg">Cause:</span><br />
                {{ selectedDisease.cause }}
              </p>
            </div>

            <div>
              <p class="text-base lg:text-lg leading-relaxed text-justify">
                <span class="font-bold text-[#0E67F6] text-lg">Symptoms:</span><br />
                {{ selectedDisease.symptoms.join(', ') }}
              </p>
            </div>

            <div>
              <p class="text-base lg:text-lg leading-relaxed text-justify">
                <span class="font-bold text-[#0E67F6] text-lg">When to Seek Help:</span><br />
                {{ selectedDisease.should_seek_professional }}
              </p>
            </div>

            <div class="bg-blue-50 rounded-2xl p-5 border-l-4 border-[#0E67F6]">
              <p class="text-sm lg:text-base text-gray-600 italic leading-relaxed">
                <span class="font-bold text-[#0E67F6] not-italic">Reference:</span><br />
                {{ selectedDisease.references }}
              </p>
            </div>
          </div>
        </div>

        <!-- Modal Footer -->
        <div class="border-t border-gray-200 p-4 lg:p-6 bg-gray-50">
          <button
            @click="closeDetails"
            class="w-full py-3 lg:py-4 bg-gradient-to-r from-[#3F86F9] to-[#0E67F6] 
                   hover:from-[#0E67F6] hover:to-[#3F86F9] text-white font-bold text-base lg:text-lg
                   rounded-2xl shadow-lg hover:shadow-xl transition-all duration-300"
          >
            Close
          </button>
        </div>
      </div>
    </div>

    <bottom-nav />
  </div>
</template>

<style scoped>
/* Ensure no horizontal scroll */
html, body {
  overflow-x: hidden !important;
  max-width: 100vw;
}
</style>