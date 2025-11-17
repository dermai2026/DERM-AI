<template>
  <div class="min-h-screen bg-gray-50 py-12 pt-25 lg:pt-10 px-4">
    <div class="max-w-4xl mx-auto">
      <!-- Header -->
      <div class="bg-white rounded-2xl shadow-2xl border border-gray-200">
        
        <!-- Title Section -->
        <div class="px-8 py-6 border-b border-gray-300 text-center">
          <h1 class="text-3xl font-extrabold tracking-wide text-gray-900">
            Terms & Conditions
          </h1>
          <p class="text-gray-500 text-sm mt-2">
            DERM-AI: Real-Time Skin Disease Detection
          </p>
        </div>

        <!-- Content -->
        <div class="p-8 space-y-6 text-sm leading-relaxed text-gray-700 text-justify">
          
          <!-- Section 1 -->
          <div>
            <h2 class="text-xl font-semibold text-gray-900 mb-3">
              1. Purpose of DERM-AI
            </h2>
            <p>
              DERM-AI is an
              <span class="font-medium text-gray-900">
                AI-powered diagnostic assistance tool
              </span>
              designed to help identify potential skin conditions. However, it
              <span class="text-red-600 font-semibold">
                does not constitute professional medical advice
              </span>.
            </p>
          </div>

          <!-- Section 2 -->
          <div>
            <h2 class="text-xl font-semibold text-gray-900 mb-3">
              2. Medical Disclaimer
            </h2>
            <ul class="list-disc pl-6 space-y-2">
              <li>Only licensed dermatologists may provide medical advice.</li>
              <li>The platform is not a substitute for consultation.</li>
              <li>In emergencies, contact a physician immediately.</li>
            </ul>
          </div>

          <!-- Section 3 -->
          <div>
            <h2 class="text-xl font-semibold text-gray-900 mb-3">
              3. Accuracy & Limitations
            </h2>
            <ul class="list-disc pl-6 space-y-2">
              <li>AI results are probabilistic, not guaranteed.</li>
              <li>Lighting and image quality affect output.</li>
              <li>False positives/negatives are possible.</li>
            </ul>
          </div>

          <!-- Section 4 -->
          <div>
            <h2 class="text-xl font-semibold text-gray-900 mb-3">
              4. User Responsibilities
            </h2>
            <ul class="list-disc pl-6 space-y-2">
              <li>Users must be 18+ or have guardian consent.</li>
              <li>No fraudulent usage.</li>
              <li>User assumes responsibility for decisions.</li>
            </ul>
          </div>

          <!-- Section 5 -->
          <div>
            <h2 class="text-xl font-semibold text-gray-900 mb-3">
              5. Data & Privacy
            </h2>
            <ul class="list-disc pl-6 space-y-2">
              <li>
                Compliant with
                <span class="font-medium text-gray-900">Data Privacy Act of 2012</span>.
              </li>
              <li>Images processed temporarily unless consented.</li>
              <li>No PII shared without consent unless required by law.</li>
              <li>Users retain access, correction, and withdrawal rights.</li>
              <li>Strong safeguards against unauthorized access.</li>
              <li>Breaches handled per NPC guidelines.</li>
            </ul>
          </div>

          <!-- Section 6 -->
          <div>
            <h2 class="text-xl font-semibold text-gray-900 mb-3">
              6. Limitation of Liability
            </h2>
            <p>
              DERM-AI and affiliates shall
              <span class="font-medium">not be held liable</span>
              for damages arising from use or misuse.
            </p>
          </div>

          <!-- Section 7 -->
          <div>
            <h2 class="text-xl font-semibold text-gray-900 mb-3">
              7. Updates & Modifications
            </h2>
            <p>
              Terms may be revised anytime. Continued use means acceptance.
            </p>
          </div>

          <!-- Section 8 -->
          <div>
            <h2 class="text-xl font-semibold text-gray-900 mb-3">
              8. Governing Law & Jurisdiction
            </h2>
            <p>
              Governed under laws of the Philippines, jurisdiction applies locally.
            </p>
          </div>

          <!-- Contact Information -->
          <div class="mt-8 pt-6 border-t border-gray-300">
            <h2 class="text-xl font-semibold text-gray-900 mb-3">
              Contact Us
            </h2>
            <p class="mb-2">
              For questions, feedback, or concerns regarding these terms, please contact us:
            </p>
            <p>
              <span class="font-semibold">Email:</span>
              <a href="https://mail.google.com/mail/?view=cm&fs=1&to=dermaispprt@gmail.com"
                class="text-blue-600 hover:underline ml-1" 
                target="_blank">
                DermAIspprt@gmail.com
              </a>
            </p>
          </div>
        </div>

        <!-- Footer -->
        <div class="px-8 py-6 bg-gray-50 rounded-b-2xl border-t border-gray-300 text-center">
          <p class="text-sm text-gray-600">
            Last Updated: November 17, 2025
          </p>
        </div>
      </div>
    </div>
  </div>
  <BottomNav />
</template>

<script setup>
import { onMounted } from 'vue'
import BottomNav from "../components/Footer.vue";
onMounted(() => {
  // Scroll to top when component mounts
  window.scrollTo(0, 0)
})
</script>