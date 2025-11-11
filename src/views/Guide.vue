<script setup>
import { ref, watch } from "vue";
import { useRouter } from "vue-router";

const showGuide = ref(false); //  Whether to show the guide modal
const currentGuide = ref(""); // "live" or "upload"
const currentStep = ref(0); // Current step index in the guide
const router = useRouter(); // Vue Router instance

const liveSteps = [ // Steps for live camera guide
  {
    title: "Step 1 – Open Camera Tool",
    text: "Launch the AI Dermatologist app and select the live camera option.",
  },
  {
    title: "Step 2 – Position the Camera",
    text: "Hold your device less than 10 cm away from the skin mark. Ensure good lighting and keep the area in focus without hair, wrinkles, or background distractions.",
  },
  {
    title: "Step 3 – Capture the Image",
    text: "Align the skin mark inside the frame. Tap to capture or let the app auto-detect when the focus is sharp.",
  },
  {
    title: "Step 4 – Receive Your Risk Assessment",
    text: "The AI will analyze the captured image within 60 seconds and provide a risk assessment with guidance on next steps.",
  },
];

const uploadSteps = [ // Steps for upload image guide
  {
    title: "Step 1 – Take a Clear Photo",
    text: "Use your phone or camera to capture the skin mark from less than 10 cm away. Keep it sharp, well-lit, and free from hair, wrinkles, or background clutter.",
  },
  {
    title: "Step 2 – Select From Gallery",
    text: "Open the AI Dermatologist app and choose the “Upload Photo” option. Browse your gallery or files to select the photo.",
  },
  {
    title: "Step 3 – Confirm and Send",
    text: "Check that the image is clear and focused, then send it to the AI system for analysis.",
  },
  {
    title: "Step 4 – Receive Your Risk Assessment",
    text: "Within 60 seconds, the AI will review your photo and provide a risk assessment with advice on next steps.",
  },
];

const openGuide = (type) => { // Open guide modal with specified type
  currentGuide.value = type;
  currentStep.value = 0;
  showGuide.value = true;
};

const closeGuide = () => { // Close guide modal
  showGuide.value = false;
};

const nextStep = () => { // Go to next step in the guide
  const steps = currentGuide.value === "live" ? liveSteps : uploadSteps;
  if (currentStep.value < steps.length - 1) {
    currentStep.value++;
  }
};

const prevStep = () => { // Go to previous step in the guide
  if (currentStep.value > 0) {
    currentStep.value--;
  }
};

const goToScanner = () => { // Close guide and navigate to scanner page
  closeGuide();
  router.push("/scan");
};

watch(showGuide, (val) => { // Watch for changes to showGuide to toggle body overflow
  if (val) {
    document.body.classList.add("overflow-hidden");
  } else {
    document.body.classList.remove("overflow-hidden");
  }
});
</script>

<template>
  <div
    class="flex flex-col items-center justify-center min-h-[calc(99vh-64px)]
           bg-gradient-to-b from-white to-blue-50
           dark:from-gray-900 dark:to-gray-800
           relative overflow-hidden px-6 transition-colors duration-300"
  >
    <!-- Blurred Background Shapes -->
    <div class="absolute top-10 left-10 w-32 h-32 bg-blue-200/30 dark:bg-blue-600/20 rounded-full blur-2xl"></div>
    <div class="absolute bottom-16 right-16 w-40 h-40 bg-blue-300/20 dark:bg-blue-600/20 rounded-full blur-3xl"></div>

    <div
      class="relative w-full max-w-6xl flex flex-col lg:flex-row items-center justify-center gap-10 lg:gap-16 z-10 transition duration-300 mt-20 mb-16 lg:mt-10 lg:mb-10"
      :class="{ 'blur-sm opacity-70': showGuide }"
    >
      <!-- LIVE OPTION -->
      <transition name="fade-slide" appear>
        <div
          class="flex-1 w-full max-w-sm lg:max-w-md flex flex-col items-center text-center
                 py-10 px-6 sm:px-8 rounded-2xl shadow-lg
                 bg-white dark:bg-gray-800
                 hover:scale-[1.02] hover:shadow-2xl
                 transition-transform duration-300"
        >
          <div class="w-14 h-14 sm:w-16 sm:h-16 mb-4 flex items-center justify-center bg-blue-100 dark:bg-blue-600/30 rounded-full shadow-md">
            <svg
              xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="currentColor"
              class="w-7 h-7 sm:w-8 sm:h-8 text-blue-600"
            >
              <path
                d="M15 12a1 1 0 0 1-1 1H2a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1h1.172a3 3 0 0 0 2.12-.879l.83-.828A1 1 0 0 1 6.827 3h2.344a1 1 0 0 1 .707.293l.828.828A3 3 0 0 0 12.828 5H14a1 1 0 0 1 1 1zM2 4a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2h-1.172a2 2 0 0 1-1.414-.586l-.828-.828A2 2 0 0 0 9.172 2H6.828a2 2 0 0 0-1.414.586l-.828.828A2 2 0 0 1 3.172 4z"
              />
              <path
                d="M8 11a2.5 2.5 0 1 1 0-5 2.5 2.5 0 0 1 0 5m0 1a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7M3 6.5a.5.5 0 1 1-1 0 .5.5 0 0 1 1 0"
              />
            </svg>
          </div>
          <h2 class="text-2xl sm:text-3xl font-extrabold text-blue-700 dark:text-blue-400 mb-4 sm:mb-6">Live</h2>

          <p class="text-gray-600 dark:text-gray-300 mb-8 sm:mb-10 text-justify leading-relaxed text-sm sm:text-base">
            Use your device’s camera to scan your skin in real-time. This method provides
            an instant preview of possible conditions…
          </p>

          <button
            @click="openGuide('live')"
            class="px-6 sm:px-8 py-2 sm:py-3 bg-gradient-to-r from-blue-600 to-blue-400
                   text-white rounded-full font-semibold text-base sm:text-lg
                   hover:opacity-90 active:scale-95 transition"
          >
            Start Live Scan
          </button>
        </div>
      </transition>

      <!-- Divider -->
      <div class="hidden lg:flex flex-col items-center justify-center text-gray-500 font-bold mx-6">
        <div class="w-px h-12 sm:h-16 bg-blue-300 dark:bg-gray-600"></div>
        <span class="my-3 bg-white dark:bg-gray-800 text-blue-600 dark:text-blue-300 px-3 py-1 rounded-full shadow">
          OR
        </span>
        <div class="w-px h-12 sm:h-16 bg-blue-300 dark:bg-gray-600"></div>
      </div>

      <div class="flex lg:hidden items-center w-full my-6">
        <div class="flex-grow h-px bg-blue-300 dark:bg-gray-600"></div>
        <span class="mx-3 bg-white dark:bg-gray-800 text-blue-600 dark:text-blue-300 px-3 py-1 rounded-full shadow">OR</span>
        <div class="flex-grow h-px bg-blue-300 dark:bg-gray-600"></div>
      </div>

      <!-- UPLOAD OPTION -->
      <transition name="fade-slide" appear>
        <div
          class="flex-1 w-full max-w-sm lg:max-w-md flex flex-col items-center text-center
                 py-10 px-6 sm:px-8 rounded-2xl shadow-lg
                 bg-white dark:bg-gray-800
                 hover:scale-[1.02] hover:shadow-2xl
                 transition-transform duration-300"
        >
          <div class="w-14 h-14 sm:w-16 sm:h-16 mb-4 flex items-center justify-center bg-blue-100 dark:bg-blue-600/30 rounded-full shadow-md">
            <svg xmlns="http://www.w3.org/2000/svg" class="w-7 h-7 sm:w-8 sm:h-8 text-blue-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v16h16V4H4zm8 12v-4m0 0v-4m0 4h4m-4 0H8" />
            </svg>
          </div>

          <h2 class="text-2xl sm:text-3xl font-extrabold text-blue-700 dark:text-blue-400 mb-4 sm:mb-6">Upload</h2>

          <p class="text-gray-600 dark:text-gray-300 mb-8 sm:mb-10 text-justify leading-relaxed text-sm sm:text-base">
            Upload a clear photo of your skin condition…
          </p>

          <button
            @click="openGuide('upload')"
            class="px-6 sm:px-8 py-2 sm:py-3 bg-gradient-to-r from-blue-600 to-blue-400
                   text-white rounded-full font-semibold text-base sm:text-lg
                   hover:opacity-90 active:scale-95 transition"
          >
            Upload Image
          </button>
        </div>
      </transition>
    </div>

    <!-- MODAL -->
    <transition name="scale-fade">
      <div v-if="showGuide" class="fixed inset-0 flex items-center justify-center z-50 px-4">
        <div
          class="bg-white dark:bg-gray-900 rounded-2xl shadow-2xl p-4 sm:p-6 md:p-8
                 w-full max-w-xs sm:max-w-md md:max-w-lg
                 max-h-[90vh] flex flex-col overflow-hidden transition-colors"
        >
          <div class="flex justify-between items-center mb-4 sm:mb-6">
            <h2 class="text-lg sm:text-xl md:text-2xl font-extrabold text-blue-600 dark:text-blue-400">
              {{ currentGuide === "live" ? "Live Camera Guide" : "Upload Guide" }}
            </h2>

            <button @click="closeGuide" class="text-gray-500 dark:text-gray-300 hover:text-gray-700 dark:hover:text-white">✕</button>
          </div>

          <div class="bg-blue-50 dark:bg-gray-800 border-l-4 border-blue-500 p-3 sm:p-4 md:p-5 rounded-lg shadow-inner">
            <h3 class="text-sm sm:text-base md:text-lg font-bold text-gray-900 dark:text-gray-100 mb-1 sm:mb-2">
              {{ currentGuide === "live" ? liveSteps[currentStep].title : uploadSteps[currentStep].title }}
            </h3>

            <p class="text-xs sm:text-sm md:text-base text-gray-700 dark:text-gray-300 leading-relaxed">
              {{ currentGuide === "live" ? liveSteps[currentStep].text : uploadSteps[currentStep].text }}
            </p>
          </div>

          <div class="flex justify-center mt-3 sm:mt-4 space-x-2">
            <span
              v-for="(step, index) in (currentGuide === 'live' ? liveSteps : uploadSteps)"
              :key="index"
              class="w-2 h-2 sm:w-3 sm:h-3 rounded-full transition"
              :class="index === currentStep ? 'bg-blue-600 dark:bg-blue-400' : 'bg-gray-300 dark:bg-gray-600'"
            ></span>
          </div>

          <div class="flex justify-between items-center mt-4 sm:mt-6">
            <button
              v-if="currentStep > 0"
              @click="prevStep"
              class="px-3 sm:px-4 py-1 sm:py-1.5 bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-200
                     rounded-full hover:bg-gray-300 dark:hover:bg-gray-600
                     text-xs sm:text-sm md:text-base transition"
            >
              Back
            </button>

            <button
              v-if="currentStep < (currentGuide === 'live' ? liveSteps.length : uploadSteps.length) - 1"
              @click="nextStep"
              class="ml-auto px-4 sm:px-6 py-1.5 sm:py-2 bg-blue-600 dark:bg-blue-500
                     text-white rounded-full hover:bg-blue-700 dark:hover:bg-blue-400
                     text-xs sm:text-sm md:text-base transition"
            >
              Next
            </button>

            <button
              v-else
              @click="goToScanner"
              class="ml-auto px-4 sm:px-6 py-1.5 sm:py-2 bg-blue-600 dark:bg-blue-500
                     text-white rounded-full hover:bg-blue-700 dark:hover:bg-blue-400
                     text-xs sm:text-sm md:text-base transition"
            >
              Continue
            </button>
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<style>
.scale-fade-enter-active,
.scale-fade-leave-active {
  transition: all 0.4s ease;
}
.scale-fade-enter-from,
.scale-fade-leave-to {
  opacity: 0;
  transform: scale(0.9);
}
.fade-slide-enter-active {
  transition: all 0.6s ease;
}
.fade-slide-enter-from {
  opacity: 0;
  transform: translateY(20px);
}
</style>
