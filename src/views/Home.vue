<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import AOS from 'aos'
import 'aos/dist/aos.css'
import BottomNav from '../components/Footer.vue'

const router = useRouter() // Router instance
const skinConditions = ref([]) // Array to hold skin condition data
const selectedDisease = ref(null) // For modal details

function goToGuide() { // Navigate to Guide page
  router.push('/guide')
}

function openDetails(disease) { // Open modal with disease details
  selectedDisease.value = disease
}

function closeDetails() { // Close modal
  selectedDisease.value = null
}

onMounted(async () => { // Load JSON data (Skin disease details) on mount
  try {
    const res = await fetch('/data.json')
    const data = await res.json()
    skinConditions.value = data.skinConditions
  } catch (err) {
    console.error('Error loading JSON:', err)
  }

  AOS.init({ // Initialize AOS for animations
    duration: 600,
    easing: 'ease-in-out',
    once: true,
  })
})
</script>


<template>
  <!-- For Lg and Md screen only --> 
  <div class="hidden md:block">
    <div class="grid grid-cols-3 md:grid">
      <!-- Left column -->
      <div class="justify-center lg:mt-16 min-md:mt-17">
        <div class="flex justify-center xl:text-8xl lg:text-7xl md:text-5xl font-extrabold">
          <p class="text-[#0E67F6]">Derm</p>
          <p class="text-black">AI</p>
        </div>

        <div class="text-right justify-end mt-2 text-[#0E67F6] xl:text-xl xl:px-16 lg:text-lg lg:px-10 md:text-base md:px-9">
          <p>AI that cares for your skin</p>
        </div>

        <div>
          <p class="text-justify mt-10 px-20 text-black xl:text-xl xl:px-15 lg:text-sm lg:px-10 lg:mt-5 md:text-sm md:mt-3 md:px-5">
            Derm-AI is a research-based tool that provides preliminary insights into skin health. By uploading or scanning an image, the system applies AI techniques to identify possible skin conditions within seconds. It is intended for awareness only and not as a substitute for professional medical diagnosis.
          </p>
        </div>

        <div class="justify-center flex mt-7 space-x-2 xl:text-3xl font-extrabold lg:text-xl lg:mt-8 md:mt-4 md:text-lg">
          <span class="text-[#0E67F6]">Scan your</span>
          <span class="text-black">skin</span>
          <span class="text-[#0E67F6]">now!</span>
        </div>

        <div class="flex justify-center mt-10 lg:mt-7">
          <button
            @click="goToGuide"
            class="bg-[#3F86F9] text-white px-4 py-3 md:py-1 rounded-4xl border-b-4 border-[#0E12F6] hover:bg-blue-600 transition-colors flex items-center gap-2 xl:text-2xl lg:text-xl cursor-pointer"
          >
            Scan My Skin
            <svg
              xmlns="http://www.w3.org/2000/svg"
              fill="none"
              viewBox="0 0 24 24"
              stroke-width="1.5"
              stroke="currentColor"
              class="xl:size-12 lg:size-8 bg-blue-600 rounded-4xl p-2 md:size-8"
            >
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                d="M13.5 4.5 21 12m0 0-7.5 7.5M21 12H3"
              />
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
        <div class="flex justify-center items-center">
          <img src="../assets/header.png" alt="Header" class="h-[90vh]" />
        </div>
      </div>
    </div>

    <div class="w-full h-3 bg-blue-500 mx-auto my-3 rounded-full mt-10"></div>
  </div>

  <!-- For Sm screens only -->
  <div class="block md:hidden">
    <div class="relative flex justify-center sm:block">
      <img src="../assets/header.png" alt="Header" class="max-h-[85vh]" />

      <div class="absolute bottom-[2vh] right-[5vw] bg-white/20 backdrop-blur-lg rounded-2xl px-3 py-1 z-30">
        <div class="flex justify-center text-[7vw] font-extrabold">
          <p class="text-[#0E67F6]">Derm</p>
          <p class="text-black">AI</p>
        </div>

        <div class="text-right justify-end mt-1 font-bold text-[#0E67F6] text-[4vw]">
          <p>AI that cares for your skin</p>
        </div>

        <div class="flex justify-center items-center mt-1">
          <button
            @click="goToGuide"
            class="flex justify-center items-center gap-2 bg-[#3F86F9] text-white font-semibold py-1 rounded-4xl border-b-4 border-[#0E12F6] hover:bg-blue-600 transition-colors cursor-pointer w-[35vw]"
          >
            <span class="text-center text-[3vw]">Scan My Skin</span>
            <svg
              xmlns="http://www.w3.org/2000/svg"
              fill="none"
              viewBox="0 0 24 24"
              stroke-width="1.5"
              stroke="currentColor"
              class="bg-blue-600 rounded-4xl p-2 size-[8vw]"
            >
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                d="M13.5 4.5 21 12m0 0-7.5 7.5M21 12H3"
              />
            </svg>
          </button>
        </div>

        <div class="flex justify-center items-center pt-2 text-[3vw]">
          <a href="/guide" class="text-gray-700 hover:text-black">
            Learn How it Works
          </a>
        </div>
      </div>
    </div>

    <div class="w-full h-2 bg-blue-500 mx-auto my-3 rounded-full mt-10"></div>
  </div>

  <!-- Section Header -->
  <div class="text-center justify-center align-middle mt-[5vh] mb-10 flex">
    <h1 class="xl:w-5xl lg:text-5xl lg:w-3xl md:w-lg md:text-2xl max-sm:text-xl max-sm:w-[90vw] min-xs:w-90 rounded-3xl font-bold bg-[#00296B] text-white p-4 backdrop-blur-sm">
      Skin Diseases
    </h1>
  </div>

  <!-- Study Description -->
  <div class="flex justify-center px-4 mb-10 z-10">
    <div class="lg:max-w-7xl lg:w-full lg:text-lg md:text-sm md:w-2xl md:p-3 max-sm:text-sm max-sm:p-3 bg-transparent border-2 rounded-2xl p-8 text-justify">
      <p>
        The study focuses on Normal Skin, Acne, Eczema, Moles, Psoriasis,
        Basal Cell Carcinoma (BCC), and Vitiligo—conditions that are among the most
        common and clinically significant in dermatology. These represent a wide range
        of skin abnormalities, from infectious and inflammatory to pigmentary and
        neoplastic disorders, making them ideal for image-based detection using deep
        learning models such as Convolutional Neural Networks (CNN). Chosen for their
        distinct visual features and high prevalence in the Philippines, these
        conditions provide a strong foundation for accurate AI-driven classification.
        Through Derm-AI, we aim to make early skin disease detection more accessible,
        reliable, and efficient for everyone.
      </p>
    </div>
  </div>

  <!-- Cards for diseases -->
  <div id="skin-container" class="px-10 grid gap-6 md:grid-cols-2 lg:grid-cols-3 z-10">
    <div
      v-for="(disease, index) in skinConditions"
      :key="disease.name"
      class="border border-gray-300 rounded-2xl shadow-cl flex flex-col hover:shadow-lg transition-all"
      :data-aos="index % 3 === 0 ? 'fade-right' : index % 3 === 1 ? 'fade-up' : 'fade-left'"
      :data-aos-delay="index * 100"
    >
      <div class="p-5 flex-1">
        <img
          :src="disease.image"
          :alt="disease.name"
          class="rounded-xl w-full h-48 object-cover mb-4"
        />

        <h2
          class="text-2xl font-bold mb-2 bg-gradient-to-r from-blue-600 to-blue-400 text-center text-white rounded-2xl"
        >
          {{ disease.name }}
        </h2>

        <div class="w-full h-1 bg-blue-500 mx-auto my-3 rounded-full"></div>

        <p class="text-gray-700 text-justify max-sm:text-sm lg:text-lg md:text-md">
          <span class="text-blue-800 max-sm:text-md lg:text-xl2 md:text-lg font-bold">Description:</span>
          {{ disease.description }}
        </p>
      </div>

      <div class="border-t border-gray-200 px-5 py-3 flex justify-start rounded-b-2xl bg-gray-50">
        <button
          class="text-blue-600 font-semibold hover:underline cursor-pointer"
          @click="openDetails(disease)"
        >
          Show more
        </button>
      </div>
    </div>
  </div>

  <!-- Modal for full description -->
  <div
    v-if="selectedDisease"
    class="fixed inset-0 bg-black bg-opacity-60 flex justify-center items-center z-50 p-4"
  >
    <div class="bg-white rounded-2xl max-w-3xl w-full shadow-lg overflow-y-auto max-h-[90vh] p-6 relative">
      <div class="flex mt-6 absolute top-4 right-8">
        <button
          class="bg-red-500 rounded-4xl font-bold text-lg px-4 text-white hover:bg-red-600 transition border-3 border-black opacity-80 hover:opacity-100"
          @click="closeDetails"
        >
          X
        </button>
      </div>

      <img
        :src="selectedDisease.image"
        :alt="selectedDisease.name"
        class="rounded-xl w-full h-64 object-cover mb-4"
      />

      <h2
        class="text-3xl font-bold mb-4 bg-gradient-to-r from-blue-600 to-blue-400 text-center text-white rounded-2xl p-2"
      >
        {{ selectedDisease.name }}
      </h2>

      <div class="w-full h-1 bg-blue-500 mx-auto my-3 rounded-full"></div>

      <div class="space-y-5">
        <p class="text-gray-700 mb-3 text-justify max-sm:text-sm lg:text-lg md:text-md">
          <span class="text-blue-800 text-lg font-bold max-sm:text-md lg:text-xl2 md:text-lg">Description:</span>
          {{ selectedDisease.description }}
        </p>
        <p class="text-gray-700 mb-3 text-justify max-sm:text-sm lg:text-lg md:text-md">
          <span class="text-blue-800 text-lg font-bold max-sm:text-md lg:text-xl2 md:text-lg">Cause:</span>
          {{ selectedDisease.cause }}
        </p>
        <p class="text-gray-700 mb-3 text-justify max-sm:text-sm lg:text-lg md:text-md">
          <span class="text-blue-800 text-lg font-bold max-sm:text-md lg:text-xl2 md:text-lg">Symptoms:</span>
          {{ selectedDisease.symptoms.join(', ') }}
        </p>
        <p class="text-gray-700 text-justify max-sm:text-sm lg:text-lg md:text-md">
          <span class="text-blue-800 text-lg font-bold max-sm:text-md lg:text-xl2 md:text-lg">When to Seek Help:</span>
          {{ selectedDisease.should_seek_professional }}
        </p>
        <p class="text-gray-700 text-justify max-sm:text-sm lg:text-lg md:text-md font-semibold italic">
          <span class="text-blue-800 text-lg font-bold max-sm:text-md lg:text-xl2 md:text-lg">Reference:</span>
          {{ selectedDisease.references }}
        </p>
      </div>
    </div>
  </div>

  <bottom-nav />
</template>
