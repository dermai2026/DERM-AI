<template>
  <div
    v-if="show"
    class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm"
    role="dialog"
    aria-modal="true"
    aria-labelledby="terms-title"
  >
    <div
      class="relative w-[95%] max-w-3xl bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900 rounded-2xl shadow-2xl border border-gray-700 animate-fadeIn"
    >
      <!-- Header -->
      <div class="px-8 py-6 border-b border-gray-700 text-center">
        <h2
          id="terms-title"
          class="text-2xl font-extrabold text-white tracking-wide drop-shadow-md"
        >
          Terms & Conditions
        </h2>
        <p class="text-gray-400 text-sm mt-1">
          DERM-AI: Real-Time Skin Disease Detection
        </p>
      </div>

      <!-- Body -->
      <div
        class="p-8 max-h-[350px] overflow-y-auto space-y-6 text-gray-200 text-sm leading-relaxed custom-scroll text-justify"
      >
        <!-- Section 1 -->
        <div>
          <h3 class="text-lg font-semibold text-white mb-2">
            1. Purpose of DERM-AI
          </h3>
          <p>
            DERM-AI is an
            <span class="font-medium text-gray-100">AI-powered diagnostic assistance tool</span>
            created to provide preliminary insights on common dermatological
            conditions including acne, eczema, psoriasis, vitiligo, atopic dermatitis,
            moles, and normal/unknown skin. It is intended strictly for
            <span class="font-medium text-gray-100">educational and informational purposes</span>
            and
            <span class="text-red-400 font-semibold">does not constitute professional medical advice, diagnosis, or treatment</span>.
          </p>
        </div>

        <!-- Section 2 -->
        <div>
          <h3 class="text-lg font-semibold text-white mb-2">
            2. Medical Disclaimer
          </h3>
          <ul class="list-disc pl-5 space-y-1">
            <li>Only licensed dermatologists or healthcare providers may provide official medical advice.</li>
            <li>The platform shall not be relied upon as a substitute for professional consultation.</li>
            <li>In cases of emergency, the user must immediately contact emergency services or a licensed physician.</li>
          </ul>
        </div>

        <!-- Section 3 -->
        <div>
          <h3 class="text-lg font-semibold text-white mb-2">
            3. Accuracy & Limitations
          </h3>
          <ul class="list-disc pl-5 space-y-1">
            <li>DERM-AI results are probabilistic and not guaranteed to be fully accurate.</li>
            <li>Environmental factors such as image quality, lighting, and device specifications may affect the output.</li>
            <li>The possibility of false positives and false negatives is inherent in AI-based analysis.</li>
          </ul>
        </div>

        <!-- Section 4 -->
        <div>
          <h3 class="text-lg font-semibold text-white mb-2">
            4. User Responsibilities
          </h3>
          <ul class="list-disc pl-5 space-y-1">
            <li>Users must be at least 18 years of age, or otherwise have verifiable parental or guardian consent.</li>
            <li>The platform must not be misused for fraudulent, misleading, or harmful purposes.</li>
            <li>The user assumes full responsibility for decisions and actions made based on the platform’s output.</li>
          </ul>
        </div>

        <!-- Section 5 -->
        <div>
          <h3 class="text-lg font-semibold text-white mb-2">
            5. Data & Privacy
          </h3>
          <ul class="list-disc pl-5 space-y-1">
            <li>
              DERM-AI operates in compliance with
              <span class="font-medium text-gray-100">
                Republic Act No. 10173 (Data Privacy Act of 2012)
              </span>,
              its Implementing Rules and Regulations, and issuances of the
              <span class="font-medium text-gray-100">National Privacy Commission (NPC)</span>.
            </li>
            <li>Uploaded images are processed temporarily for analysis and are not permanently stored unless explicit consent is granted.</li>
            <li>No personally identifiable information (PII) is collected beyond operational necessity, nor shared with third parties without user consent, unless required by law.</li>
            <li>Users retain their legal rights under the Data Privacy Act, including the rights to access, correction, and withdrawal of consent.</li>
            <li>DERM-AI employs organizational, physical, and technical safeguards to protect sensitive information against unauthorized access or misuse.</li>
            <li>In the event of a data breach, notifications and remedial actions shall be carried out in accordance with NPC guidelines.</li>
          </ul>
        </div>

        <!-- Section 6 -->
        <div>
          <h3 class="text-lg font-semibold text-white mb-2">
            6. Limitation of Liability
          </h3>
          <p>
            DERM-AI, including its developers and institutional affiliates such as the
            University of Rizal System, shall
            <span class="font-medium text-gray-100">not be held liable</span>
            for any direct, indirect, incidental, or consequential damages arising
            from the use or misuse of the platform, except as expressly required by law.
          </p>
        </div>

        <!-- Section 7 -->
        <div>
          <h3 class="text-lg font-semibold text-white mb-2">
            7. Updates & Modifications
          </h3>
          <p>
            DERM-AI reserves the right to revise, update, or modify these Terms & Conditions
            at any time in order to comply with evolving laws, improve platform accuracy,
            or enhance user experience. Continued use of the service shall constitute acceptance of such revisions.
          </p>
        </div>

        <!-- Section 8 -->
        <div>
          <h3 class="text-lg font-semibold text-white mb-2">
            8. Governing Law & Jurisdiction
          </h3>
          <p>
            These Terms & Conditions shall be governed and interpreted under the laws
            of the <span class="font-medium text-gray-100">Republic of the Philippines</span>.
            Any disputes shall be resolved under the exclusive jurisdiction of the competent courts within the Philippines.
          </p>
        </div>
      </div>

      <!-- Checkboxes -->
      <div class="px-8 py-4 space-y-3">
        <label class="flex items-start gap-3 cursor-pointer group">
          <input type="checkbox" v-model="checkbox1" class="peer hidden" />
          <span
            class="h-5 w-5 flex items-center justify-center rounded-md border border-gray-500 transition-all duration-300 peer-checked:bg-green-500 peer-checked:scale-110"
          >
            <svg
              v-if="checkbox1"
              xmlns="http://www.w3.org/2000/svg"
              class="h-3.5 w-3.5 text-white animate-check"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              stroke-width="3"
            >
              <path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7" />
            </svg>
          </span>
          <span class="text-gray-300 group-hover:text-white transition">
            I have read and understood the Terms and Conditions.
          </span>
        </label>

        <label class="flex items-start gap-3 cursor-pointer group">
          <input type="checkbox" v-model="checkbox2" class="peer hidden" />
          <span
            class="h-5 w-5 flex items-center justify-center rounded-md border border-gray-500 transition-all duration-300 peer-checked:bg-green-500 peer-checked:scale-110"
          >
            <svg
              v-if="checkbox2"
              xmlns="http://www.w3.org/2000/svg"
              class="h-3.5 w-3.5 text-white animate-check"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              stroke-width="3"
            >
              <path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7" />
            </svg>
          </span>
          <span class="text-gray-300 group-hover:text-white transition">
            I consent to the processing of my data for research purposes.
          </span>
        </label>
      </div>

      <!-- Buttons -->
      <div class="flex justify-center gap-6 px-8 py-6 border-t border-gray-700">
        <!-- Decline -->
        <button
          type="button"
          @click="handleDecline"
          class="px-6 py-2.5 rounded-lg text-white font-medium bg-red-600 hover:bg-red-700 transition transform hover:scale-105 active:scale-95 disabled:opacity-70 disabled:cursor-wait flex items-center gap-2"
          :disabled="loading"
        >
          <span v-if="loadingType === 'decline'" class="loader"></span>
          <span>{{ loadingType === "decline" ? "Processing..." : "Decline" }}</span>
        </button>

        <!-- Accept -->
        <button
          type="button"
          @click="handleAccept"
          :disabled="!checkbox1 || !checkbox2 || loading"
          :class="[
            'px-6 py-2.5 rounded-lg font-semibold transition transform flex items-center gap-2',
            !checkbox1 || !checkbox2 || loading
              ? 'bg-gray-500 text-gray-800 cursor-not-allowed'
              : 'bg-green-500 text-white hover:bg-green-600 hover:scale-105 active:scale-95',
          ]"
        >
          <span v-if="loadingType === 'accept'" class="loader"></span>
          <span>{{ loadingType === "accept" ? "Processing..." : "Accept" }}</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";

const props = defineProps({
  show: { type: Boolean, default: false },
});
const emit = defineEmits(["accepted", "declined"]);

const checkbox1 = ref(false);
const checkbox2 = ref(false);

const loading = ref(false);
const loadingType = ref(""); // "accept" or "decline"

const handleAccept = () => {
  if (!checkbox1.value || !checkbox2.value) return;
  loading.value = true;
  loadingType.value = "accept";
  setTimeout(() => {
    emit("accepted");
    checkbox1.value = false;
    checkbox2.value = false;
    loading.value = false;
    loadingType.value = "";
  }, 1000); // 1 second loading
};

const handleDecline = () => {
  loading.value = true;
  loadingType.value = "decline";
  setTimeout(() => {
    checkbox1.value = false;
    checkbox2.value = false;
    emit("declined");
    loading.value = false;
    loadingType.value = "";
  }, 1000); // 1 second loading
};
</script>

<style scoped>
/* Popup animation */
@keyframes fadeIn {
  from {
    opacity: 0;
    transform: scale(0.9);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}
.animate-fadeIn {
  animation: fadeIn 0.4s ease-out;
}

/* Check animation */
@keyframes checkPop {
  0% {
    transform: scale(0.2);
    opacity: 0;
  }
  50% {
    transform: scale(1.3);
    opacity: 1;
  }
  100% {
    transform: scale(1);
  }
}
.animate-check {
  animation: checkPop 0.3s ease-out forwards;
}

/* Loader animation */
.loader {
  border: 3px solid rgba(255, 255, 255, 0.3);
  border-top: 3px solid white;
  border-radius: 50%;
  width: 16px;
  height: 16px;
  animation: spin 0.6s linear infinite;
}
@keyframes spin {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}

/* Custom Scrollbar */
.custom-scroll::-webkit-scrollbar {
  width: 6px;
}
.custom-scroll::-webkit-scrollbar-thumb {
  background: #444;
  border-radius: 3px;
}
.custom-scroll::-webkit-scrollbar-thumb:hover {
  background: #666;
}
</style>
