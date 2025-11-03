<script setup>
</script>

<template>
  <footer class="bg-blue-900 text-white py-12 mt-10">
    <div
      class="max-w-7xl mx-auto px-4 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-x-20 text-left"
    >
      <!-- Logo & Description -->
      <div>
        <h2 class="text-2xl font-bold mb-4">
          Derm<span class="text-blue-300">AI</span>
        </h2>
        <p class="text-gray-300 text-justify text-sm leading-relaxed font-semibold">
          DermAI is a research-based diagnostic assistance system. It is not
          intended to replace professional medical advice, diagnosis, or
          treatment. Users are encouraged to consult a certified dermatologist
          for any medical concerns.
        </p>
      </div>

      <!-- Quick Links -->
      <div>
        <h3 class="text-lg font-bold mb-3 ">Quick Links</h3>
        <ul class="space-y-2 text-gray-300 text-lg">
         <li><router-link to="/Home" class="hover:text-blue-300 transition underline">Home</router-link></li>
          <li><router-link to="/Gallery" class="hover:text-blue-300 transition underline">Gallery</router-link></li>
        </ul>
      </div>

      <!-- Support -->
      <div>
        <h3 class="text-lg font-bold mb-3 ">Support</h3>
        <ul class="space-y-2 text-gray-300 text-lg">
         <li><router-link to="/Guide" class="hover:text-blue-300 transition underline">Guide</router-link></li>
         <li><router-link to="/PrivacyNotice" class="hover:text-blue-300 transition underline">Privacy Policy</router-link></li>
        </ul>
      </div>
      

      <!-- Contact -->
      <div>
        <h3 class="text-gray-400 text-md font-semibold mb-3 ">For questions, feedback, or collaborations related to the Derm AI research project, you may reach us via:</h3>
        <p>Email:</p>
        <p class="text-gray-300 text-md font-semibold mb-1 underline"> DermAIspprt@gmail.com</p>
      </div>
    </div>

    <!-- Bottom Line -->
    <div class="border-t border-blue-800 pt-5 text-center text-sm text-gray-400 mt-10">
      DermAI | All rights reserved.
      <p>Copyright © 2026 </p>
    </div>
  </footer>
</template>