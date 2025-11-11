<script setup>
import BottomNav from '../components/Footer.vue'
</script>

<template>
  <!-- Header section -->
  <section
    class="relative w-full bg-blue-800 dark:bg-blue-900 h-[30vw] flex justify-center items-end transition-colors duration-300"
  >
    <h1
      class="absolute top-[5vw] text-white text-[3.5vw] font-extrabold z-20"
    >
      ABOUT US
    </h1>

    <div class="absolute bottom-[-18vw] flex justify-center w-full z-10">
      <img 
        src="/src/assets/About_us.png" 
        alt="About Us Header" 
        class="w-[80vw] rounded-2xl shadow-lg object-cover"
      />
    </div>
  </section>

  <!-- History section -->
  <section class="mt-[25vw] p-2 max-w-6xl mx-auto">
    <div class="grid grid-cols-1 sm:grid-cols-2 xl:gap-10 lg:gap-4 sm:gap-3 items-center md:mb-15 max-sm:mb-10">

      <div class="flex justify-center order-1 sm:order-2">
        <img
          src="/src/assets/Group_pic_2.jpg"
          alt="Our Mission and Vision"
          class="rounded-2xl shadow-lg lg:w-[40vw] max-sm:w-[70vw] object-cover"
        />
      </div>

      <div
        class="text-justify bg-white/30 dark:bg-gray-800/60 backdrop-blur-lg border border-white/30 dark:border-gray-700 shadow-lg z-40 rounded-2xl p-[3vh] order-2 sm:order-1 transition-colors"
      >
        <h2
          class="max-sm:text-[5vw] md:text-[3vw] text-center font-bold mb-3 text-blue-900 dark:text-blue-300"
        >
          History
        </h2>

        <p
          class="max-sm:text-[3vw] md:text-[2vw] lg:text-[1.5vw] text-gray-800 dark:text-gray-200 font-semibold"
        >
          DERM-AI began as a thesis project by a group of Computer Engineering students...
        </p>
      </div>

    </div>
  </section>

  <!-- Mission section lg/md -->
  <section class="hidden md:flex relative items-center justify-center">
    <div class="w-screen">
      <img
        src="/src/assets/URS_2.jpg"
        alt="URS image"
        class="h-auto w-full object-cover"
      />
    </div>

    <div
      class="text-justify bg-white/50 dark:bg-gray-800/70 backdrop-blur-lg border border-white/30 dark:border-gray-700 shadow-lg rounded-2xl absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 flex flex-col items-center justify-center p-[3vw] w-[70vw] transition-colors"
    >
      <h2 class="md:text-[3vw] text-center font-bold mb-3 text-blue-900 dark:text-blue-300">
        Mission
      </h2>
      <p class="md:text-[2vw] text-black dark:text-gray-200 font-semibold">
        Our mission is to create an AI-powered dermatologic analysis tool...
      </p>
    </div>
  </section>

  <!-- Mission section sm only -->
  <section class="flex sm:hidden relative items-center justify-center">
    <div class="w-screen">
      <img
        src="/src/assets/URS_3.jpg"
        alt="URS image"
        class="h-auto w-full object-cover"
      />
    </div>

    <div
      class="text-justify bg-white/50 dark:bg-gray-800/60 backdrop-blur-lg border border-white/30 dark:border-gray-600 shadow-lg rounded-2xl absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 flex flex-col items-center justify-center p-[3vw] w-[70vw] transition-colors"
    >
      <h2 class="text-center font-bold mb-3 text-blue-900 dark:text-blue-300">
        Mission
      </h2>
      <p class="text-black dark:text-gray-200 font-semibold">
        Our mission is to create an AI-powered dermatologic analysis tool...
      </p>
    </div>
  </section>

  <!-- Values section -->
  <section class="mt-[5vw] p-2 max-w-6xl mx-auto">
    <div class="grid grid-cols-1 sm:grid-cols-2 xl:gap-10 lg:gap-4 sm:gap-3 items-center md:mb-15 max-sm:mb-10">

      <div class="flex justify-center">
        <img
          src="/src/assets/Title_Defense.jpg"
          alt="Our Mission and Vision"
          class="rounded-2xl shadow-lg lg:w-[80vh] max-sm:w-[70vw] object-cover"
        />
      </div>

      <div
        class="text-justify bg-white/20 dark:bg-gray-800/60 backdrop-blur-lg border border-white/30 dark:border-gray-600 shadow-lg z-40 rounded-2xl p-[3vh] transition-colors"
      >
        <h2
          class="text-center font-bold mb-3 text-blue-900 dark:text-blue-300 max-sm:text-[5vw] md:text-[3vw] lg:text-[3vw]"
        >
          Project Values
        </h2>

        <p class="text-gray-800 dark:text-gray-200 font-semibold m-3">
          <span class="font-bold text-blue-700 dark:text-blue-400">Integrity:</span>
          We ensure all data is handled responsibly...
        </p>

        <p class="text-gray-800 dark:text-gray-200 font-semibold m-3">
          <span class="font-bold text-blue-700 dark:text-blue-400">Innovation:</span>
          We continuously explore new AI technologies...
        </p>

        <p class="text-gray-800 dark:text-gray-200 font-semibold m-3">
          <span class="font-bold text-blue-700 dark:text-blue-400">Collaboration:</span>
          We value partnerships...
        </p>

        <p class="text-gray-800 dark:text-gray-200 font-semibold m-3">
          <span class="font-bold text-blue-700 dark:text-blue-400">Accessibility:</span>
          We strive to make screening tools more accessible...
        </p>
      </div>

    </div>
  </section>

  <!-- Team Section -->
  <section class="w-full bg-blue-800 dark:bg-blue-900 py-10 mb-[8vw] transition-colors">
    <div class="text-white text-center lg:text-5xl md:text-4xl max-sm:text-2xl font-extrabold mb-8">
      OUR TEAM
    </div>

    <div class="grid grid-cols-1 md:grid-cols-5 lg:grid-cols-5 gap-4 w-full px-4">

      <!-- Reusable card style -->
      <template v-for="member in [
        { name:'James Patrick Medina', link:'https://www.linkedin.com/in/james-patrick-medina-8685b0368' },
        { name:'Keith Ashley Vallestero', link:'https://www.linkedin.com/in/keith-vallestero-3875aa368' },
        { name:'John Menju Cordial', link:'https://www.linkedin.com/in/john-menju-cordial?' },
        { name:'Ernest Vincent Lato', link:'https://www.linkedin.com/in/ernest-vincent-lato' },
        { name:'Steven Louis Balais', link:null }
      ]" :key="member.name">

        <a
          v-if="member.link"
          :href="member.link"
          target="_blank"
          rel="noopener noreferrer"
          class="group"
        >
          <div
            class="relative rounded-xl overflow-hidden shadow-lg bg-white dark:bg-gray-800 transform transition duration-300 group-hover:scale-105 group-hover:-translate-y-2"
          >
            <img src="/img/menju.png" alt="Image" class="object-cover w-full h-110 md:h-60 max-sm:h-40" />
            <div
              class="absolute bottom-0 w-full bg-black/60 dark:bg-black/70 text-white text-center text-lg font-semibold py-2"
            >
              {{ member.name }}
            </div>
          </div>
        </a>

        <div
          v-else
          class="relative rounded-xl overflow-hidden shadow-lg bg-white dark:bg-gray-800 transform transition duration-300 hover:scale-105 hover:-translate-y-2"
        >
          <img src="/img/menju.png" alt="Image" class="object-cover w-full h-110 md:h-60 max-sm:h-40" />
          <div
            class="absolute bottom-0 w-full bg-black/60 dark:bg-black/80 text-white text-center text-lg font-semibold py-2"
          >
            Steven Louis Balais
          </div>
        </div>

      </template>

    </div>
  </section>

  <BottomNav />
</template>
