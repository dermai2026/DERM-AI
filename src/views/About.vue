<script setup>
import { ref, computed } from 'vue'
import BottomNav from '../components/Footer.vue'

// Team members data for better maintainability
const teamMembers = ref([
  { 
    name: 'James Patrick Medina', 
    link: 'https://www.linkedin.com/in/james-patrick-medina-8685b0368',
    img: '/img/james.png',
    role: 'Team Member'
  },
  { 
    name: 'Keith Ashley Vallestero', 
    link: 'https://www.linkedin.com/in/keith-vallestero-3875aa368',
    img: '/img/keith.png',
    role: 'Team Member'
  },
  { 
    name: 'John Menju Cordial', 
    link: 'https://www.linkedin.com/in/john-menju-cordial?',
    img: '/img/menju.jpg',
    role: 'Team Member'
  },
  { 
    name: 'Ernest Vincent Lato', 
    link: 'https://www.linkedin.com/in/ernest-vincent-lato-575937385/',
    img: '/img/ernest.jpg',
    role: 'Team Member'
  },
  { 
    name: 'Steven Louis Balais', 
    link: 'https://www.linkedin.com/in/steven-louis-ballais-6554b3384/',
    img: '/img/steven.jpg',
    role: 'Team Member'
  }
])

// Core values data
const coreValues = ref([
  {
    title: 'Integrity',
    description: 'We ensure all data is handled responsibly with the highest ethical standards, maintaining user privacy and security at all times.',
    icon: '🛡️'
  },
  {
    title: 'Innovation',
    description: 'We continuously explore new AI technologies and methodologies to improve dermatologic screening accuracy and accessibility.',
    icon: '💡'
  },
  {
    title: 'Collaboration',
    description: 'We value partnerships with healthcare professionals, researchers, and communities to create meaningful impact.',
    icon: '🤝'
  },
  {
    title: 'Accessibility',
    description: 'We strive to make screening tools more accessible to underserved communities, breaking down barriers to healthcare.',
    icon: '🌍'
  }
])
</script>

<template>
  <div class="min-h-screen bg-gradient-to-b from-gray-50 to-white dark:from-gray-900 overflow-hidden dark:to-gray-800 transition-colors duration-300">
    
    <!-- Header section with parallax effect -->
    <section
      class="relative w-full bg-gradient-to-br from-blue-700 via-blue-800 to-blue-900 dark:from-blue-900 dark:via-blue-950 dark:to-gray-900 pt-24 pb-48 md:pb-56 lg:pb-64 flex flex-col justify-start items-center overflow-visible transition-colors duration-300"
    >
      <!-- Decorative background pattern -->
      <div class="absolute inset-0 opacity-10">
        <div class="absolute inset-0 bg-gradient-to-br from-transparent via-white to-transparent"></div>
      </div>

      <h1
        class="text-white text-3xl md:text-5xl lg:text-6xl font-extrabold z-20 tracking-wide drop-shadow-lg animate-fade-in mb-20 md:mb-24"
      >
        ABOUT US
      </h1>

      <div class="w-full flex justify-center px-4 md:px-8">
        <img 
          src="/src/assets/About_us.png" 
          alt="About Us - DERM-AI Team" 
          class="w-full max-w-5xl rounded-3xl shadow-2xl object-cover transform hover:scale-[1.02] transition-transform duration-500 border-4 border-white dark:border-gray-700"
        />
      </div>
    </section>

    <!-- History section with improved layout -->
    <section class="py-12 md:py-16 px-4 max-w-7xl mx-auto">
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 lg:gap-12 items-center">

        <div 
          class="flex justify-center order-1 lg:order-2"
          data-aos="fade-left"
        >
          <img
            src="/src/assets/Group_pic_2.jpg"
            alt="DERM-AI Team Photo"
            class="rounded-3xl shadow-2xl w-full max-w-lg object-cover transform hover:scale-105 transition-transform duration-500"
          />
        </div>

        <div
          class="bg-white/80 dark:bg-gray-800/80 backdrop-blur-xl border border-gray-200 dark:border-gray-700 shadow-xl rounded-3xl p-6 md:p-8 lg:p-10 order-2 lg:order-1 transition-all duration-300 hover:shadow-2xl"
          data-aos="fade-right"
        >
          <div class="flex items-center gap-3 mb-6">
            <div class="h-1 w-12 bg-gradient-to-r from-blue-600 to-blue-400 rounded-full"></div>
            <h2 class="text-2xl md:text-3xl lg:text-4xl font-bold text-blue-900 dark:text-blue-300">
              Our History
            </h2>
          </div>

          <p class="text-base md:text-lg text-gray-700 dark:text-gray-300 leading-relaxed">
            DERM-AI began as a thesis project by a group of Computer Engineering students 
            passionate about leveraging artificial intelligence to solve real-world healthcare 
            challenges. What started as an academic endeavor has evolved into a comprehensive 
            dermatologic analysis tool designed to make skin health screening more accessible 
            and efficient for everyone.
          </p>
        </div>

      </div>
    </section>

    <!-- Mission section - unified responsive design -->
    <section class="relative py-20 md:py-32 my-12 overflow-hidden">
      <!-- Background image with overlay -->
      <div class="absolute inset-0">
        <picture>
          <source media="(min-width: 768px)" srcset="/src/assets/URS_2.jpg">
          <img
            src="/src/assets/URS_3.jpg"
            alt="University Research Symposium"
            class="w-full h-full object-cover"
          />
        </picture>
        <div class="absolute inset-0 bg-gradient-to-b from-black/40 via-black/50 to-black/40"></div>
      </div>

      <!-- Mission content card -->
      <div class="relative z-10 flex items-center justify-center px-4">
        <div
          class="bg-white/90 dark:bg-gray-800/90 backdrop-blur-xl border border-white/50 dark:border-gray-600 shadow-2xl rounded-3xl p-8 md:p-12 lg:p-16 max-w-4xl w-full transition-all duration-300 hover:shadow-3xl transform hover:scale-[1.02]"
          data-aos="zoom-in"
        >
          <div class="flex items-center justify-center gap-3 mb-6">
            <div class="h-1 w-16 bg-gradient-to-r from-blue-600 to-blue-400 rounded-full"></div>
            <h2 class="text-3xl md:text-4xl lg:text-5xl font-bold text-blue-900 dark:text-blue-300 text-center">
              Our Mission
            </h2>
            <div class="h-1 w-16 bg-gradient-to-l from-blue-600 to-blue-400 rounded-full"></div>
          </div>
          
          <p class="text-lg md:text-xl lg:text-2xl text-gray-800 dark:text-gray-200 font-medium leading-relaxed text-center">
            Our mission is to create an AI-powered dermatologic analysis tool that empowers 
            individuals to take proactive steps toward skin health. By combining cutting-edge 
            technology with user-friendly design, we aim to bridge the gap between advanced 
            medical screening and everyday accessibility.
          </p>
        </div>
      </div>
    </section>

    <!-- Values section with improved cards -->
    <section class="py-12 md:py-16 px-4 max-w-7xl mx-auto">
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 lg:gap-12 items-center">

        <div 
          class="flex justify-center"
          data-aos="fade-right"
        >
          <img
            src="/src/assets/Title_Defense.jpg"
            alt="DERM-AI Title Defense Presentation"
            class="rounded-3xl shadow-2xl w-full max-w-lg object-cover transform hover:scale-105 transition-transform duration-500"
          />
        </div>

        <div
          class="bg-white/80 dark:bg-gray-800/80 backdrop-blur-xl border border-gray-200 dark:border-gray-700 shadow-xl rounded-3xl p-6 md:p-8 lg:p-10 transition-all duration-300 hover:shadow-2xl"
          data-aos="fade-left"
        >
          <div class="flex items-center gap-3 mb-8">
            <div class="h-1 w-12 bg-gradient-to-r from-blue-600 to-blue-400 rounded-full"></div>
            <h2 class="text-2xl md:text-3xl lg:text-4xl font-bold text-blue-900 dark:text-blue-300">
              Core Values
            </h2>
          </div>

          <div class="space-y-6">
            <div 
              v-for="(value, index) in coreValues" 
              :key="value.title"
              class="group p-4 rounded-2xl bg-gradient-to-r from-blue-50 to-transparent dark:from-gray-700/50 dark:to-transparent hover:from-blue-100 dark:hover:from-gray-700 transition-all duration-300 border-l-4 border-blue-500 dark:border-blue-400"
            >
              <div class="flex items-start gap-3">
                <span class="text-2xl flex-shrink-0 group-hover:scale-110 transition-transform duration-300">
                  {{ value.icon }}
                </span>
                <div>
                  <h3 class="font-bold text-lg text-blue-700 dark:text-blue-400 mb-2">
                    {{ value.title }}
                  </h3>
                  <p class="text-gray-700 dark:text-gray-300 text-sm md:text-base leading-relaxed">
                    {{ value.description }}
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>

      </div>
    </section>

    <!-- Team Section with enhanced cards -->
    <section class="w-full bg-gradient-to-br from-blue-700 via-blue-800 to-blue-900 dark:from-blue-900 dark:via-blue-950 dark:to-gray-900 py-16 md:py-20 mt-12 transition-colors duration-300">
      
      <div class="text-center mb-12 px-4">
        <h2 class="text-white text-3xl md:text-4xl lg:text-5xl font-extrabold mb-4 tracking-wide">
          MEET OUR TEAM
        </h2>
        <div class="h-1 w-24 bg-white/80 mx-auto rounded-full"></div>
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-6 md:gap-8 max-w-7xl mx-auto px-4">
        
        <div
          v-for="member in teamMembers"
          :key="member.name"
          class="group"
          data-aos="fade-up"
        >
          <component
            :is="member.link ? 'a' : 'div'"
            :href="member.link"
            target="_blank"
            rel="noopener noreferrer"
            :aria-label="member.link ? `Visit ${member.name}'s LinkedIn profile` : member.name"
            class="block"
          >
            <div
              class="relative rounded-2xl overflow-hidden shadow-xl bg-white dark:bg-gray-800 transform transition-all duration-500 hover:scale-105 hover:-translate-y-3 hover:shadow-2xl"
            >
              <!-- Image container with overlay effect -->
              <div class="relative overflow-hidden">
                <img 
                  :src="member.img" 
                  :alt="`${member.name} - ${member.role}`" 
                  class="object-cover w-full h-48 md:h-64 transition-transform duration-700 group-hover:scale-110"
                />
                
                <!-- LinkedIn icon overlay on hover -->
                <div 
                  v-if="member.link"
                  class="absolute inset-0 bg-blue-600/0 group-hover:bg-blue-600/80 transition-all duration-300 flex items-center justify-center"
                >
                  <svg 
                    class="w-12 h-12 text-white opacity-0 group-hover:opacity-100 transform scale-75 group-hover:scale-100 transition-all duration-300"
                    fill="currentColor" 
                    viewBox="0 0 24 24"
                  >
                    <path d="M19 0h-14c-2.761 0-5 2.239-5 5v14c0 2.761 2.239 5 5 5h14c2.762 0 5-2.239 5-5v-14c0-2.761-2.238-5-5-5zm-11 19h-3v-11h3v11zm-1.5-12.268c-.966 0-1.75-.79-1.75-1.764s.784-1.764 1.75-1.764 1.75.79 1.75 1.764-.783 1.764-1.75 1.764zm13.5 12.268h-3v-5.604c0-3.368-4-3.113-4 0v5.604h-3v-11h3v1.765c1.396-2.586 7-2.777 7 2.476v6.759z"/>
                  </svg>
                </div>
              </div>

              <!-- Name label with gradient -->
              <div
                class="absolute bottom-0 w-full bg-gradient-to-t from-black/90 via-black/80 to-transparent text-white text-center font-semibold py-4 px-2 transition-all duration-300"
              >
                <p class="text-base md:text-lg group-hover:text-blue-300 transition-colors duration-300">
                  {{ member.name }}
                </p>
              </div>

              <!-- Hover border effect -->
              <div class="absolute inset-0 border-2 border-transparent group-hover:border-blue-400 rounded-2xl transition-all duration-300 pointer-events-none"></div>
            </div>
          </component>
        </div>

      </div>
    </section>

    <BottomNav />
  </div>
</template>

<style scoped>
/* Smooth animations */
@keyframes fade-in {
  from {
    opacity: 0;
    transform: translateY(-20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.animate-fade-in {
  animation: fade-in 0.8s ease-out;
}

/* Custom shadow for extra depth */
.shadow-3xl {
  box-shadow: 0 35px 60px -15px rgba(0, 0, 0, 0.3);
}

/* Smooth scrolling */
html {
  scroll-behavior: smooth;
  overflow-x: hidden;
}
body{
  overflow-x: hidden;
}
</style>