<script setup>
</script>

<template>
  <footer class="bg-blue-900 text-white py-5 mt-20">
    <div class="max-w-6xl mx-auto px-5 space-y-4 text-left">

      <!-- Logo & Description -->
      <div>
        <h2 class="text-2xl font-bold mb-2">
          Derm<span class="text-blue-300">AI</span>
        </h2>
        <p class="text-gray-300 text-justify text-sm leading-relaxed font-semibold">
          DermAI is a research-based diagnostic assistance system. It is not
          intended to replace professional medical advice, diagnosis, or
          treatment. Users are encouraged to consult a certified dermatologist
          for any medical concerns.
        </p>
      </div>

      <!-- Links Section (Quick Links + Support Side by Side) -->
      <div class="grid grid-cols-2 gap-8 md:grid-cols-2 lg:grid-cols-2">
        <!-- Quick Links -->
        <div>
          <h3 class="text-lg font-bold mb-2">Quick Links</h3>
          <ul class="space-y-2 text-gray-300 text-base">
            <li>
              <router-link
                to="/Home"
                class="hover:text-blue-300 transition underline"
                >Home</router-link
              >
            </li>
            <li>
              <router-link
                to="/Gallery"
                class="hover:text-blue-300 transition underline"
                >Gallery</router-link
              >
            </li>
          </ul>
        </div>

        <!-- Support -->
        <div>
          <h3 class="text-lg font-bold mb-2">Support</h3>
          <ul class="space-y-2 text-gray-300 text-base">
            <li>
              <router-link
                to="/Guide"
                class="hover:text-blue-300 transition underline"
                >Guide</router-link
              >
            </li>
            <li>
              <router-link
                to="/PrivacyNotice"
                class="hover:text-blue-300 transition underline"
                >Privacy Policy</router-link
              >
            </li>
          </ul>
        </div>
      </div>

      <!-- Contact -->
      <div>
        <p class="text-gray-300 text-sm mb-2">
          For questions, feedback, or collaborations related to the Derm AI research project, you may reach us via:
        </p>
        <p class="text-sm">
          <span class="font-semibold">Email Us:</span>
          <a
            href="https://mail.google.com/mail/?view=cm&fs=1&to=dermaispprt@gmail.com"
            class="hover:underline text-blue-300"
            target="_blank"
            >DermAIspprt@gmail.com</a
          >
        </p>
      </div>
    </div>

    <!-- Bottom Line -->
    <div
      class="border-t border-blue-800 pt-5 text-center text-sm text-gray-400 mt-10"
    >
      DermAI | All rights reserved.
      <p>Copyright © 2026</p>
    </div>
  </footer>
</template>