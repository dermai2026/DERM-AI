<script setup>
import { RouterView } from 'vue-router'
import BottomNav from '../components/Footer.vue'
</script>

<template>

<section class="relative w-full bg-blue-800 h-[30vw] flex justify-center items-end">
  <!-- Title -->
  <h1 class="absolute top-[5vw] text-white text-[3.5vw] font-extrabold z-20">ABOUT US</h1>

  <!-- Image overlapping -->
  <div class="absolute bottom-[-18vw] flex justify-center w-full z-10">
    <img 
      src="/src/assets/About_us.png" 
      alt="About Us Header" 
      class="w-[80vw] rounded-2xl shadow-lg object-cover"
    />
  </div>
</section>

<section class="mt-[25vw] p-2 max-w-6xl mx-auto">
  <div class="grid grid-cols-1 sm:grid-cols-2 xl:gap-10 lg:gap-4 sm:gap-3 items-center md:mb-15 max-sm:mb-10">
    <!-- Image (shows first on small screens) -->
    <div class="flex justify-center order-1 sm:order-2">
      <img
        src="/src/assets/Group_pic_2.jpg"
        alt="Our Mission and Vision"
        class="rounded-2xl shadow-lg lg:w-[40vw] max-sm:w-[70vw] object-cover"
      />
    </div>
    <!-- Text (shows second on small screens) -->
    <div class="text-justify bg-white/20 backdrop-blur-lg border border-white/30 shadow-lg z-40 rounded-2xl p-[3vh] order-2 sm:order-1">
      <h2 class="max-sm:text-[5vw] md:text-[3vw] lg:text-[3vw] text-center font-bold mb-3 text-blue-900">History</h2>
      <p class="max-sm:text-[3vw] md:text-[2vw] lg:text-[1.5vw] text-gray-800 font-semibold">
DERM-AI began as a thesis project by a group of Computer Engineering students from the University of Rizal System – Antipolo Campus. Motivated by the growing role of artificial intelligence in healthcare, the team sought to develop a system that could assist dermatologists in identifying common skin diseases through image analysis. The idea was born from a shared vision to make early skin assessment more accessible and efficient, especially in areas with limited access to specialists.      </p>
    </div>
  </div>
</section>

<section class="hidden md:flex relative items-center justify-center">
  <div class="w-screen">
    <img src="/src/assets/URS_2.jpg" alt="URS image" class="h-auto w-full object-cover" />
  </div>

  <div class="text-justify bg-white/50 backdrop-blur-lg border border-white/30 shadow-lg z-40 rounded-2xl absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 flex flex-col items-center justify-center p-[3vw] w-[70vw]">
    <h2 class="max-sm:text-[6vw] md:text-[3vw] text-center font-bold mb-3 text-blue-900">Mission</h2>
    <p class="max-sm:text-[4vw] md:text-[2vw] text-black font-semibold">
      Our mission is to create an AI-powered dermatologic analysis tool that supports medical professionals in making faster, data-driven preliminary assessments. We aim to enhance healthcare delivery through technology—bridging the gap between patients and dermatologists while upholding accuracy, safety, and ethical data use.
    </p>
  </div>
</section>

<section class="flex sm:hidden relative items-center justify-center">
  <div class="w-screen">
    <img src="/src/assets/URS_3.jpg" alt="URS image" class="h-auto w-full object-cover" />
  </div>

  <div class="text-justify bg-white/50 backdrop-blur-sm border border-white/30 shadow-lg z-40 rounded-2xl absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 flex flex-col items-center justify-center p-[3vw] w-[70vw]">
    <h2 class="max-sm:text-[5vw] md:text-[3vw] text-center font-bold mb-3 text-blue-900">Mission</h2>
    <p class="max-sm:text-[3vw] md:text-[2vw] text-black font-semibold">
      Our mission is to create an AI-powered dermatologic analysis tool that supports medical professionals in making faster, data-driven preliminary assessments. We aim to enhance healthcare delivery through technology—bridging the gap between patients and dermatologists while upholding accuracy, safety, and ethical data use.
    </p>
  </div>
</section>

<section class="mt-[5vw] p-2 max-w-6xl mx-auto">
  <div class="grid grid-cols-1 sm:grid-cols-2 xl:gap-10 lg:gap-4 sm:gap-3 items-center md:mb-15 max-sm:mb-10">
    <!-- Image (shows first on small screens) -->
    <div class="flex justify-center">
      <img
        src="/src/assets/Title_Defense.jpg"
        alt="Our Mission and Vision"
        class="rounded-2xl shadow-lg lg:w-[80vh]  max-sm:w-[70vw] object-cover"
      />
    </div>
    <!-- Text (shows second on small screens) -->
    <div class="text-justify bg-white/20 backdrop-blur-lg border border-white/30 shadow-lg z-40 rounded-2xl p-[3vh]">
      <h2 class="max-sm:text-[5vw] md:text-[3vw] lg:text-[3vw] text-center font-bold mb-3 text-blue-900">Project Values</h2>

<p class="max-sm:text-[3vw] md:text-[2vw] lg:text-[1.5vw] text-gray-800 font-semibold m-3">
  <span class="font-bold text-blue-700">Integrity:</span> We ensure all data is handled responsibly and in compliance with the Data Privacy Act of 2012.
</p>

<p class="max-sm:text-[3vw] md:text-[2vw] lg:text-[1.5vw] text-gray-800 font-semibold m-3">
<span class="font-bold text-blue-700">Innovation:</span> We continuously explore new AI technologies to improve skin disease detection.
</p>

<p class="max-sm:text-[3vw] md:text-[2vw] lg:text-[1.5vw] text-gray-800 font-semibold m-3">
<span class="font-bold text-blue-700">Collaboration:</span> We value partnerships with clinics, medical experts, and research institutions to ensure clinical relevance.
</p>

<p class="max-sm:text-[3vw] md:text-[2vw] lg:text-[1.5vw] text-gray-800 font-semibold m-3">
<span class="font-bold text-blue-700">Accessibility:</span> We strive to make dermatological screening tools more accessible to the Filipino community.
</p>
    </div>
  </div>
</section>

<section class="w-full bg-blue-900 py-10 mb-[8vw]">
  <div class="text-white text-center lg:text-5xl md:text-4xl max-sm:text-2xl font-extrabold mb-8">
    OUR TEAM
  </div>

  <div class="grid grid-cols-1 sm:grid-cols-1 md:grid-cols-5 lg:grid-cols-5 gap-4 w-full px-4">
    <!-- Team member -->
     <a  href="https://www.linkedin.com/in/james-patrick-medina-8685b0368"
  target="_blank"
  rel="noopener noreferrer">
    <div class="relative rounded-xl overflow-hidden shadow-lg transform transition duration-300 hover:scale-105 hover:-translate-y-2">
      <img src="/img/menju.png" alt="Image 1" class="object-cover w-full h-110 min-lg:h-90 md:h-60 max-sm:h-40"/>
      <div class="absolute bottom-0 w-full bg-black/60 text-white text-center text-lg font-semibold py-2">
        James Patrick Medina
      </div>
    </div>
    </a>

    <a  href="https://www.linkedin.com/in/keith-vallestero-3875aa368"
  target="_blank"
  rel="noopener noreferrer">
    <div class="relative rounded-xl overflow-hidden shadow-lg transform transition duration-300 hover:scale-105 hover:-translate-y-2">
      <img src="/img/menju.png" alt="Image 2" class="object-cover w-full h-110 min-lg:h-90 md:h-60 max-sm:h-40" />
      <div class="absolute bottom-0 w-full bg-black/60 text-white text-center text-lg font-semibold py-2">
        Keith Ashley Vallestero
      </div>
    </div>
    </a>

      <a  href="https://www.linkedin.com/in/john-menju-cordial?utm_source=share&utm_campaign=share_via&utm_content=profile&utm_medium=android_app"
  target="_blank"
  rel="noopener noreferrer">
    <div class="relative rounded-xl overflow-hidden shadow-lg transform transition duration-300 hover:scale-105 hover:-translate-y-2">
      <img src="/img/menju.png" alt="Image 3" class="object-cover w-full h-110 min-lg:h-90 md:h-60 max-sm:h-40 " />
      <div class="absolute bottom-0 w-full bg-black/60 text-white text-center text-lg font-semibold py-2">
        John Menju Cordial
      </div>
    </div>
    </a>

    <a  href="https://www.linkedin.com/in/ernest-vincent-lato-575937385?utm_source=share&utm_campaign=share_via&utm_content=profile&utm_medium=android_app"
  target="_blank"
  rel="noopener noreferrer">
    <div class="relative rounded-xl overflow-hidden shadow-lg transform transition duration-300 hover:scale-105 hover:-translate-y-2">
      <img src="/img/menju.png" alt="Image 4" class="object-cover w-full h-110 min-lg:h-90 md:h-60 max-sm:h-40" />
      <div class="absolute bottom-0 w-full bg-black/60 text-white text-center text-lg font-semibold py-2">
        Earnest Vincent Lato
      </div>
    </div>
    </a>

    <div class="relative rounded-xl overflow-hidden shadow-lg transform transition duration-300 hover:scale-105 hover:-translate-y-2">
      <img src="/img/menju.png" alt="Image 5" class="object-cover w-full h-110 min-lg:h-90 md:h-60 max-sm:h-40 " />
      <div class="absolute bottom-0 w-full bg-black/60 text-white text-center text-lg font-semibold py-2">
        Steven Louis Balais
      </div>
    </div>
  </div>
</section>

<div
    v-if="selectedDisease"
    class="fixed inset-0 bg-black bg-opacity-60 flex justify-center items-center z-50 p-4"
  >
    <div
      class="bg-white rounded-2xl max-w-3xl w-full shadow-lg overflow-y-auto max-h-[90vh] p-6 relative"
    >
      <div class="flex mt-6 absolute top-4 right-8">
        <button
          class="bg-red-500 rounded-2xl text-lg px-4 text-white hover:bg-red-600 transition border-2 border-black opacity-80 hover:opacity-100"
          @click="closeDetails"
        >
          Close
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

       <!-- Divider line -->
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
      <p class="text-gray-700 text-justify max-sm:text-sm lg:text-lg md:text-md">
        <span class="text-blue-800 text-lg font-bold max-sm:text-md lg:text-xl2 md:text-lg">Reference</span>
        {{ selectedDisease.references}}
      </p>
</div>
    </div>
  </div>
<BottomNav/>

</template>


