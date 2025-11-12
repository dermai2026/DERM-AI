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
  <div class="overflow-x-hidden w-screen max-w-screen bg-gradient-to-b from-white to-blue-50">

    <!-- Hero Section - Desktop & Tablet -->
    <div class="hidden md:block">
      <div class="container mx-auto px-6 lg:px-12 py-12">
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
          
          <!-- Left Content -->
          <div class="space-y-8" data-aos="fade-right">
            <!-- Logo -->
            <div class="flex items-baseline space-x-2">
              <h1 class="text-6xl lg:text-7xl xl:text-8xl font-extrabold text-blue-600">Derm</h1>
              <h1 class="text-6xl lg:text-7xl xl:text-8xl font-extrabold text-gray-900">AI</h1>
            </div>

            <!-- Tagline -->
            <p class="text-xl lg:text-2xl text-blue-600 font-semibold">
              AI that cares for your skin
            </p>

            <!-- Description -->
            <p class="text-lg text-gray-700 leading-relaxed">
              Derm-AI is a research-based tool that provides preliminary insights into skin health. 
              By uploading or scanning an image, the system applies AI techniques to identify possible
              skin conditions within seconds. It is intended for awareness only and not as a substitute
              for professional medical diagnosis.
            </p>

            <!-- CTA Section -->
            <div class="space-y-4">
              <p class="text-2xl font-bold">
                <span class="text-blue-600">Scan your</span>
                <span class="text-gray-900"> skin</span>
                <span class="text-blue-600"> now!</span>
              </p>

              <button
                @click="goToGuide"
                class="group bg-gradient-to-r from-blue-600 to-blue-500 hover:from-blue-700 hover:to-blue-600 text-white font-semibold px-8 py-4 rounded-2xl shadow-lg hover:shadow-xl transform hover:scale-105 transition-all duration-300 flex items-center gap-3"
              >
                <span class="text-xl">Scan My Skin</span>
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke-width="2"
                  stroke="currentColor"
                  class="w-10 h-10 bg-blue-700 rounded-xl p-2 group-hover:translate-x-1 transition-transform"
                >
                  <path stroke-linecap="round" stroke-linejoin="round" d="M13.5 4.5 21 12m0 0-7.5 7.5M21 12H3" />
                </svg>
              </button>

              <a 
                href="/guide" 
                class="inline-block text-gray-600 hover:text-blue-600 font-medium transition-colors"
              >
                Learn How it Works →
              </a>
            </div>
          </div>

          <!-- Right Image -->
          <div class="relative" data-aos="fade-left">
            <div class="absolute inset-0 bg-blue-200 rounded-full blur-3xl opacity-30 transform -translate-y-12"></div>
            <img 
              src="../assets/header.png" 
              alt="Derm-AI Skin Analysis" 
              class="relative z-10 w-full h-auto max-h-[600px] object-contain drop-shadow-2xl"
            />
          </div>
        </div>
      </div>
    </div>

    <!-- Hero Section - Mobile -->
    <div class="block md:hidden relative min-h-[90vh] flex items-center justify-center">
      <!-- Background Image -->
      <div class="absolute inset-0">
        <img 
          src="../assets/header.png" 
          alt="Header" 
          class="w-full h-full object-cover opacity-20"
        />
        <div class="absolute inset-0 bg-gradient-to-b from-white/80 to-blue-50/80"></div>
      </div>

      <!-- Content -->
      <div class="relative z-10 px-6 py-12 text-center space-y-6">
        <!-- Logo -->
        <div class="flex items-baseline justify-center space-x-2">
          <h1 class="text-5xl font-extrabold text-blue-600">Derm</h1>
          <h1 class="text-5xl font-extrabold text-gray-900">AI</h1>
        </div>

        <!-- Tagline -->
        <p class="text-lg text-blue-600 font-semibold">
          AI that cares for your skin
        </p>

        <!-- CTA -->
        <div class="space-y-4 pt-4">
          <button
            @click="goToGuide"
            class="bg-gradient-to-r from-blue-600 to-blue-500 hover:from-blue-700 hover:to-blue-600 text-white font-semibold px-6 py-3 rounded-2xl shadow-lg flex items-center justify-center gap-3 mx-auto transform hover:scale-105 transition-all"
          >
            <span>Scan My Skin</span>
            <svg
              xmlns="http://www.w3.org/2000/svg"
              fill="none"
              viewBox="0 0 24 24"
              stroke-width="2"
              stroke="currentColor"
              class="w-8 h-8 bg-blue-700 rounded-lg p-1.5"
            >
              <path stroke-linecap="round" stroke-linejoin="round" d="M13.5 4.5 21 12m0 0-7.5 7.5M21 12H3" />
            </svg>
          </button>

          <a 
            href="/guide" 
            class="inline-block text-gray-600 hover:text-blue-600 font-medium"
          >
            Learn How it Works →
          </a>
        </div>
      </div>
    </div>

    <!-- Divider -->
    <div class="container mx-auto px-6">
      <div class="w-full h-1 bg-gradient-to-r from-blue-400 via-blue-600 to-blue-400 rounded-full"></div>
    </div>

    <!-- Skin Diseases Section -->
    <div class="container mx-auto px-6 lg:px-12 py-16">
      
      <!-- Section Header -->
      <div class="text-center mb-12" data-aos="fade-up">
        <h2 class="inline-block text-4xl lg:text-5xl font-bold bg-gradient-to-r from-blue-600 to-blue-800 text-white px-12 py-4 rounded-3xl shadow-lg">
          Skin Diseases
        </h2>
      </div>

      <!-- Study Description -->
      <div class="max-w-5xl mx-auto mb-16" data-aos="fade-up" data-aos-delay="100">
        <div class="bg-white rounded-2xl shadow-lg p-8 border-2 border-blue-100">
          <div class="flex items-start space-x-4">
            <div class="flex-shrink-0">
              <div class="w-12 h-12 bg-blue-100 rounded-xl flex items-center justify-center">
                <svg class="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
                </svg>
              </div>
            </div>
            <div>
              <h3 class="text-xl font-bold text-gray-900 mb-3">About This Study</h3>
              <p class="text-gray-700 leading-relaxed">
                The study focuses on Normal Skin, Acne, Eczema, Moles, Psoriasis, Basal Cell Carcinoma (BCC), 
                and Vitiligo—conditions that are clinically significant in dermatology. These were selected based 
                on their prevalence, visual distinctiveness, and importance in early detection and treatment.
              </p>
            </div>
          </div>
        </div>
      </div>

      <!-- Disease Cards Grid -->
      <div class="grid gap-8 md:grid-cols-2 lg:grid-cols-3">
        <div
          v-for="(disease, index) in skinConditions"
          :key="disease.name"
          class="group bg-white rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 overflow-hidden border border-gray-100 hover:border-blue-300 transform hover:-translate-y-2"
          :data-aos="index % 3 === 0 ? 'fade-right' : index % 3 === 1 ? 'fade-up' : 'fade-left'"
          :data-aos-delay="index * 100"
        >
          <!-- Image -->
          <div class="relative overflow-hidden h-64">
            <img 
              v-if="disease.image" 
              :src="disease.image" 
              :alt="disease.name" 
              class="w-full h-full object-cover group-hover:scale-110 transition-transform duration-300"
            />
            <div v-else class="w-full h-full bg-gray-200 flex justify-center items-center text-gray-400">
              No Image Available
            </div>
            
            <!-- Gradient Overlay -->
            <div class="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent opacity-0 group-hover:opacity-100 transition-opacity"></div>
          </div>

          <!-- Content -->
          <div class="p-6 space-y-4">
            <!-- Title -->
            <h3 class="text-2xl font-bold text-center bg-gradient-to-r from-blue-600 to-blue-400 text-white py-2 px-4 rounded-xl">
              {{ disease.name }}
            </h3>

            <!-- Divider -->
            <div class="w-full h-1 bg-gradient-to-r from-blue-400 to-blue-600 rounded-full"></div>

            <!-- Description -->
            <p class="text-gray-700 text-sm leading-relaxed line-clamp-4">
              <span class="font-bold text-blue-800">Description:</span>
              {{ disease.description }}
            </p>
          </div>

          <!-- Footer Button -->
          <div class="border-t border-gray-100 px-6 py-4 bg-gray-50 group-hover:bg-blue-50 transition-colors">
            <button 
              class="text-blue-600 font-semibold hover:text-blue-800 flex items-center gap-2 group/btn"
              @click="openDetails(disease)"
            >
              <span>Show more</span>
              <svg class="w-4 h-4 group-hover/btn:translate-x-1 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"/>
              </svg>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Disease Details Modal -->
    <transition name="modal-fade">
      <div
        v-if="selectedDisease"
        class="fixed inset-0 bg-black/60 backdrop-blur-sm flex justify-center items-center z-50 p-4"
        @click.self="closeDetails"
      >
        <div class="bg-white rounded-3xl max-w-3xl w-full shadow-2xl overflow-hidden max-h-[90vh] flex flex-col">
          
          <!-- Header -->
          <div class="relative">
            <!-- Image -->
            <div class="h-72 overflow-hidden">
              <img
                v-if="selectedDisease?.image"
                :src="selectedDisease.image"
                :alt="selectedDisease.name"
                class="w-full h-full object-cover"
              />
              <div v-else class="w-full h-full bg-gray-200 flex justify-center items-center text-gray-400">
                No Image Available
              </div>
            </div>

            <!-- Close Button -->
            <button
              @click="closeDetails"
              class="absolute top-4 right-4 w-10 h-10 bg-white/90 hover:bg-white text-red-500 hover:text-red-600 rounded-full shadow-lg flex items-center justify-center transition-all hover:scale-110"
            >
              <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
              </svg>
            </button>

            <!-- Title Overlay -->
            <div class="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/80 to-transparent p-6">
              <h2 class="text-3xl font-bold text-white">
                {{ selectedDisease.name }}
              </h2>
            </div>
          </div>

          <!-- Content -->
          <div class="overflow-y-auto p-8 space-y-6">
            <div class="space-y-4">
              <!-- Description -->
              <div class="bg-blue-50 rounded-xl p-4">
                <h3 class="text-lg font-bold text-blue-800 mb-2 flex items-center gap-2">
                  <svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                    <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd"/>
                  </svg>
                  Description
                </h3>
                <p class="text-gray-700 leading-relaxed">
                  {{ selectedDisease.description || 'No description available.' }}
                </p>
              </div>

              <!-- Cause -->
              <div class="bg-purple-50 rounded-xl p-4">
                <h3 class="text-lg font-bold text-purple-800 mb-2 flex items-center gap-2">
                  <svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                    <path fill-rule="evenodd" d="M11.3 1.046A1 1 0 0112 2v5h4a1 1 0 01.82 1.573l-7 10A1 1 0 018 18v-5H4a1 1 0 01-.82-1.573l7-10a1 1 0 011.12-.38z" clip-rule="evenodd"/>
                  </svg>
                  Cause
                </h3>
                <p class="text-gray-700 leading-relaxed">
                  {{ selectedDisease.cause || 'N/A' }}
                </p>
              </div>

              <!-- Symptoms -->
              <div class="bg-orange-50 rounded-xl p-4">
                <h3 class="text-lg font-bold text-orange-800 mb-2 flex items-center gap-2">
                  <svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                    <path fill-rule="evenodd" d="M6 2a1 1 0 00-1 1v1H4a2 2 0 00-2 2v10a2 2 0 002 2h12a2 2 0 002-2V6a2 2 0 00-2-2h-1V3a1 1 0 10-2 0v1H7V3a1 1 0 00-1-1zm0 5a1 1 0 000 2h8a1 1 0 100-2H6z" clip-rule="evenodd"/>
                  </svg>
                  Symptoms
                </h3>
                <p class="text-gray-700 leading-relaxed">
                  {{ selectedDisease.symptoms?.join(', ') || 'N/A' }}
                </p>
              </div>

              <!-- When to Seek Help -->
              <div class="bg-red-50 rounded-xl p-4 border-l-4 border-red-500">
                <h3 class="text-lg font-bold text-red-800 mb-2 flex items-center gap-2">
                  <svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                    <path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd"/>
                  </svg>
                  When to Seek Help
                </h3>
                <p class="text-gray-700 leading-relaxed">
                  {{ selectedDisease.should_seek_professional || 'N/A' }}
                </p>
              </div>

              <!-- Reference -->
              <div class="bg-gray-50 rounded-xl p-4">
                <h3 class="text-lg font-bold text-gray-800 mb-2 flex items-center gap-2">
                  <svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                    <path fill-rule="evenodd" d="M12.586 4.586a2 2 0 112.828 2.828l-3 3a2 2 0 01-2.828 0 1 1 0 00-1.414 1.414 4 4 0 005.656 0l3-3a4 4 0 00-5.656-5.656l-1.5 1.5a1 1 0 101.414 1.414l1.5-1.5zm-5 5a2 2 0 012.828 0 1 1 0 101.414-1.414 4 4 0 00-5.656 0l-3 3a4 4 0 105.656 5.656l1.5-1.5a1 1 0 10-1.414-1.414l-1.5 1.5a2 2 0 11-2.828-2.828l3-3z" clip-rule="evenodd"/>
                  </svg>
                  Reference
                </h3>
                <p class="text-gray-600 text-sm italic leading-relaxed">
                  {{ selectedDisease.references || 'N/A' }}
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </transition>

    <bottom-nav />
  </div>
</template>

<style scoped>
html, body {
  overflow-x: hidden !important;
}

/* Line clamp utility */
.line-clamp-4 {
  display: -webkit-box;
  -webkit-line-clamp: 4;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

/* Modal fade animation */
.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.3s ease;
}

.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}

.modal-fade-enter-active .bg-white,
.modal-fade-leave-active .bg-white {
  transition: transform 0.3s ease;
}

.modal-fade-enter-from .bg-white,
.modal-fade-leave-to .bg-white {
  transform: scale(0.95);
}
</style>