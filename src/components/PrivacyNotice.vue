<template>
  <div
    v-if="show"
    class="fixed inset-0 z-50 flex items-center justify-center
           bg-black/50 backdrop-blur-sm"
    role="dialog"
    aria-modal="true"
    aria-labelledby="terms-title"
  >
    <div
      class="relative w-[95%] max-w-3xl
             rounded-2xl shadow-2xl border
             animate-fadeIn
             bg-white border-gray-200
             text-gray-800
             dark:bg-gradient-to-br dark:from-gray-900 dark:via-gray-800 dark:to-gray-900
             dark:border-gray-700 dark:text-gray-200"
    >
      <!-- Header -->
      <div class="px-8 py-6 border-b border-gray-300 dark:border-gray-700 text-center">
        <h2
          id="terms-title"
          class="text-2xl font-extrabold tracking-wide
                 text-gray-900 dark:text-white"
        >
          Terms & Conditions
        </h2>
        <p class="text-gray-500 dark:text-gray-400 text-sm mt-1">
          DERM-AI: Real-Time Skin Disease Detection
        </p>
      </div>

      <!-- Body -->
      <div
        class="p-8 max-h-[350px] overflow-y-auto space-y-6 text-sm leading-relaxed custom-scroll
               text-gray-700 dark:text-gray-200 text-justify"
      >
        <!-- Section 1 -->
        <div>
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">
            1. Purpose of DERM-AI
          </h3>
          <p>
            DERM-AI is an
            <span class="font-medium text-gray-900 dark:text-gray-100">
              AI-powered diagnostic assistance tool
            </span>
            … 
            <span class="text-red-600 dark:text-red-400 font-semibold">
              does not constitute professional medical advice
            </span>.
          </p>
        </div>

        <!-- Section 2 -->
        <div>
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">
            2. Medical Disclaimer
          </h3>
          <ul class="list-disc pl-5 space-y-1">
            <li>Only licensed dermatologists may provide medical advice.</li>
            <li>The platform is not a substitute for consultation.</li>
            <li>In emergencies, contact a physician immediately.</li>
          </ul>
        </div>

        <!-- Section 3 -->
        <div>
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">
            3. Accuracy & Limitations
          </h3>
          <ul class="list-disc pl-5 space-y-1">
            <li>AI results are probabilistic, not guaranteed.</li>
            <li>Lighting and image quality affect output.</li>
            <li>False positives/negatives are possible.</li>
          </ul>
        </div>

        <!-- Section 4 -->
        <div>
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">
            4. User Responsibilities
          </h3>
          <ul class="list-disc pl-5 space-y-1">
            <li>Users must be 18+ or have guardian consent.</li>
            <li>No fraudulent usage.</li>
            <li>User assumes responsibility for decisions.</li>
          </ul>
        </div>

        <!-- Section 5 -->
        <div>
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">
            5. Data & Privacy
          </h3>
          <ul class="list-disc pl-5 space-y-1">
            <li>
              Compliant with
              <span class="font-medium text-gray-900 dark:text-gray-100">Data Privacy Act of 2012</span>.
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
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">
            6. Limitation of Liability
          </h3>
          <p>
            DERM-AI and affiliates shall
            <span class="font-medium">not be held liable</span>
            for damages arising from use or misuse.
          </p>
        </div>

        <!-- Section 7 -->
        <div>
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">
            7. Updates & Modifications
          </h3>
          <p>
            Terms may be revised anytime. Continued use means acceptance.
          </p>
        </div>

        <!-- Section 8 -->
        <div>
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">
            8. Governing Law & Jurisdiction
          </h3>
          <p>
            Governed under laws of the Philippines, jurisdiction applies locally.
          </p>
        </div>
      </div>

      <!-- Checkboxes -->
      <div class="px-8 py-4 space-y-3">
        <label class="flex items-start gap-3 cursor-pointer group">
          <input type="checkbox" v-model="checkbox1" class="peer hidden" />
          <span
            class="h-5 w-5 flex items-center justify-center rounded-md border
                   border-gray-500 dark:border-gray-400
                   peer-checked:bg-green-500 peer-checked:scale-110 transition-all"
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
          <span class="text-gray-600 dark:text-gray-300 group-hover:text-black dark:group-hover:text-white transition">
            I have read and understood the Terms and Conditions.
          </span>
        </label>

        <label class="flex items-start gap-3 cursor-pointer group">
          <input type="checkbox" v-model="checkbox2" class="peer hidden" />
          <span
            class="h-5 w-5 flex items-center justify-center rounded-md border
                   border-gray-500 dark:border-gray-400
                   peer-checked:bg-green-500 peer-checked:scale-110 transition-all"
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
          <span class="text-gray-600 dark:text-gray-300 group-hover:text-black dark:group-hover:text-white transition">
            I consent to the processing of my data for research purposes.
          </span>
        </label>
      </div>

      <!-- Buttons -->
      <div class="flex justify-center gap-6 px-8 py-6 border-t border-gray-300 dark:border-gray-700">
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
              ? 'bg-gray-300 text-gray-500 cursor-not-allowed dark:bg-gray-600 dark:text-gray-400'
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
