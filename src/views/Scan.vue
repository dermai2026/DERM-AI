<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick, computed } from "vue";
import Cropper from "cropperjs";
import "cropperjs/dist/cropper.min.css";

const showCard = ref(false);
const showResults = ref(false);
const isCameraOn = ref(false);
const videoRef = ref(null);
const fileInputRef = ref(null);
const uploadedImage = ref(null);
const tempImage = ref(null);
const showCropper = ref(false);

let cropperInstance = null;
let stream = null;

// Camera
const startCamera = async () => {
  try {
    uploadedImage.value = null;
    stream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: "user" },
    });
    if (videoRef.value) videoRef.value.srcObject = stream;
    isCameraOn.value = true;
  } catch (e) {
    console.error("Camera error:", e);
  }
};
const stopCamera = () => {
  if (stream) {
    stream.getTracks().forEach((t) => t.stop());
    stream = null;
  }
  if (videoRef.value) videoRef.value.srcObject = null;
  isCameraOn.value = false;
};

// Upload
const handleFileUpload = async (event) => {
  const file = event.target.files?.[0];
  if (!file) return;
  stopCamera();

  if (cropperInstance) {
    cropperInstance.destroy();
    cropperInstance = null;
  }
  if (tempImage.value) {
    URL.revokeObjectURL(tempImage.value);
    tempImage.value = null;
  }

  tempImage.value = URL.createObjectURL(file);
  showCropper.value = true;
  document.body.style.overflow = "hidden";
  await nextTick();
  initCropper();
};

// Cropper
const initCropper = () => {
  const img = document.getElementById("cropperImage");
  if (!img) return;
  if (cropperInstance) cropperInstance.destroy();
  cropperInstance = new Cropper(img, {
    aspectRatio: 1,
    viewMode: 1,
    autoCropArea: 1,
    responsive: true,
    movable: true,
    zoomable: true,
    background: true,
  });
};

const confirmCrop = () => {
  if (!cropperInstance) return;
  const canvas = cropperInstance.getCroppedCanvas({
    maxWidth: 800,
    maxHeight: 800,
  });
  uploadedImage.value = canvas.toDataURL("image/png");

  cropperInstance.destroy();
  cropperInstance = null;
  showCropper.value = false;
  document.body.style.overflow = "";

  if (tempImage.value) {
    URL.revokeObjectURL(tempImage.value);
    tempImage.value = null;
  }
  if (fileInputRef.value) fileInputRef.value.value = "";
};

const cancelCrop = () => {
  if (cropperInstance) {
    cropperInstance.destroy();
    cropperInstance = null;
  }
  showCropper.value = false;
  document.body.style.overflow = "";
  if (tempImage.value) {
    URL.revokeObjectURL(tempImage.value);
    tempImage.value = null;
  }
  if (fileInputRef.value) fileInputRef.value.value = "";
};

// Predict
const canPredict = computed(() => {
  return isCameraOn.value || uploadedImage.value !== null;
});

const proceedToResults = () => {
  setTimeout(() => {
    showResults.value = true;
  }, 300); // slight delay for staggered animation
};

// Mount / Unmount
onMounted(() => {
  setTimeout(() => (showCard.value = true), 300);
});
onBeforeUnmount(() => {
  stopCamera();
  if (cropperInstance) cropperInstance.destroy();
  document.body.style.overflow = "";
});
</script>

<template>
  <div
    class="flex items-center justify-center h-[90.5dvh] bg-gradient-to-b from-white to-blue-50 overflow-hidden px-2 pt-5"
  >
    <!-- Wrapper -->
    <div class="w-full flex flex-col items-center scale-95 sm:scale-100">
      <!-- Main content wrapper -->
      <div
        class="w-full max-w-[1300px] flex flex-col lg:flex-row items-stretch justify-center gap-6"
      >
        <!-- Scanner Card -->
        <transition name="fade-slide" appear>
          <div
            v-if="showCard"
            class="relative shrink-0 w-full sm:w-[480px] bg-white/80 backdrop-blur-md rounded-2xl shadow-xl flex flex-col items-center justify-between p-5 sm:p-8 space-y-6 border border-white/40"
          >
            <!-- Attached Logo -->
            <div class="absolute -top-10 -left-2 flex items-center space-x-1">
              <span
                class="text-3xl sm:text-4xl font-extrabold text-[#0e67f6] border-b-4 border-[#0e67f6] pr-1"
              >
                Derm
              </span>
              <span class="text-3xl sm:text-4xl font-extrabold text-black">
                AI
              </span>
            </div>

            <!-- Title -->
            <div class="text-center space-y-1 mt-4">
              <h2
                class="text-lg sm:text-2xl font-extrabold text-gray-900 tracking-wide"
              >
                AI-Powered Skin Analysis
              </h2>
              <p class="text-xs sm:text-sm text-gray-600">
                Use your camera or upload an image to begin
              </p>
            </div>

            <!-- Buttons -->
            <div
              class="flex w-full flex-col sm:flex-row sm:space-x-3 space-y-2 sm:space-y-0"
            >
              <!-- Start Camera -->
              <button
                @click="startCamera"
                :disabled="isCameraOn"
                :class="[
                  'flex-1 flex items-center justify-center space-x-2 py-2 rounded-full shadow-md transition font-medium text-sm sm:text-base',
                  isCameraOn
                    ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                    : 'bg-gradient-to-r from-[#0e67f6] to-indigo-600 text-white hover:scale-105 hover:shadow-blue-400/50',
                ]"
              >
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  class="h-4 w-4"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    stroke-width="2"
                    d="M3 7h2l2-3h10l2 3h2a1 1 0 011 1v11a1 1 0 01-1 1H3a1 1 0 01-1-1V8a1 1 0 011-1z"
                  />
                  <circle
                    cx="12"
                    cy="13"
                    r="4"
                    stroke="currentColor"
                    stroke-width="2"
                  />
                </svg>
                <span>Start Camera</span>
              </button>

              <!-- Stop Camera -->
              <button
                @click="stopCamera"
                :disabled="!isCameraOn"
                :class="[
                  'flex-1 flex items-center justify-center space-x-2 py-2 rounded-full shadow-md transition font-medium text-sm sm:text-base',
                  !isCameraOn
                    ? 'bg-gray-200 text-gray-400 cursor-not-allowed'
                    : 'bg-gray-200 text-gray-700 hover:scale-105 hover:shadow-gray-400/40 hover:bg-gray-300',
                ]"
              >
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  fill="currentColor"
                  class="h-4 w-4"
                  viewBox="0 0 24 24"
                >
                  <rect x="6" y="6" width="12" height="12" rx="2" />
                </svg>
                <span>Stop Camera</span>
              </button>

              <!-- Upload File -->
              <label
                for="fileInput"
                class="flex-1 flex items-center justify-center space-x-2 py-2 bg-gradient-to-r from-[#0e67f6] to-indigo-600 text-white rounded-full shadow-md cursor-pointer hover:scale-105 hover:shadow-blue-400/50 transition font-medium text-sm sm:text-base"
              >
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  class="h-4 w-4"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    stroke-width="2"
                    d="M4 16v2a2 2 0 002 2h12a2 2 0 002-2v-2M12 12V4m0 0l-4 4m4-4l4 4"
                  />
                </svg>
                <span>Choose File</span>
              </label>
              <input
                ref="fileInputRef"
                type="file"
                id="fileInput"
                accept="image/*"
                class="hidden"
                @change="handleFileUpload"
              />
            </div>

            <!-- Camera Feed / Image Preview -->
            <div
              class="w-[220px] h-[220px] sm:w-[280px] sm:h-[280px] md:w-[320px] md:h-[320px] border-2 border-dashed border-gray-300 rounded-xl shadow-inner bg-gray-100 flex items-center justify-center overflow-hidden relative"
            >
              <video
                v-show="isCameraOn"
                ref="videoRef"
                autoplay
                playsinline
                muted
                class="block w-full h-full object-cover rounded-xl"
              ></video>
              <img
                v-if="uploadedImage && !isCameraOn"
                :src="uploadedImage"
                alt="Uploaded Preview"
                class="w-full h-full object-contain rounded-xl"
              />
              <div
                v-show="!isCameraOn && !uploadedImage"
                class="flex flex-col items-center justify-center h-full text-gray-400"
              >
                <span class="absolute top-2 text-xs italic">📷 Ready</span>
              </div>
            </div>

            <!-- Predict -->
            <button
              @click="proceedToResults"
              :disabled="!canPredict"
              :class="[
                'w-full sm:w-2/3 py-2 sm:py-3 font-semibold rounded-full shadow-lg transition flex items-center justify-center space-x-2 text-sm sm:text-base',
                canPredict
                  ? 'bg-gradient-to-r from-[#0e67f6] to-indigo-600 text-white hover:scale-110 hover:shadow-blue-500/50'
                  : 'bg-gray-300 text-gray-500 cursor-not-allowed',
              ]"
            >
              <svg
                xmlns="http://www.w3.org/2000/svg"
                class="h-4 w-4"
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
              >
                <path
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  stroke-width="2"
                  d="M13 16h-1v-4h-1m1-4h.01M12 9h.01M21 12c0 4.97-4.03 9-9 9s-9-4.03-9-9 4.03-9 9-9 9 4.03 9 9z"
                />
              </svg>
              <span>Predict Image</span>
            </button>
          </div>
        </transition>

        <!-- Results Card -->
        <transition name="fade-slide" appear>
          <div
            v-if="showResults"
            class="flex-1 bg-white/80 backdrop-blur-md rounded-2xl shadow-xl flex flex-col justify-between p-5 sm:p-8 space-y-6 border border-white/40"
          >
            <!-- Title -->
            <div class="text-left space-y-1">
              <h2
                class="text-lg sm:text-2xl font-extrabold text-gray-900 tracking-wide"
              >
                Results & Analysis
              </h2>
              <p class="text-xs sm:text-sm text-gray-600">
                Top predictions and feedback
              </p>
            </div>

            <!-- Results fields -->
            <div class="space-y-4 flex-1">
              <div class="flex items-center">
                <label class="w-24 font-semibold text-gray-700">TOP 1</label>
                <div
                  class="flex-1 border rounded-md bg-white px-3 py-2 text-gray-700"
                ></div>
              </div>
              <div class="flex items-center">
                <label class="w-24 font-semibold text-gray-700">TOP 2</label>
                <div
                  class="flex-1 border rounded-md bg-white px-3 py-2 text-gray-700"
                ></div>
              </div>
              <div class="flex items-center">
                <label class="w-24 font-semibold text-gray-700">TOP 3</label>
                <div
                  class="flex-1 border rounded-md bg-white px-3 py-2 text-gray-700"
                ></div>
              </div>
              <div>
                <label class="block font-semibold text-gray-700 mb-1">
                  DESCRIPTION
                </label>
                <div
                  class="w-full border rounded-md bg-white px-3 py-4 text-gray-700 min-h-[80px]"
                ></div>
              </div>
              <div>
                <label class="block font-semibold text-gray-700 mb-1">
                  FEEDBACK
                </label>
                <div
                  class="w-full border rounded-md bg-white px-3 py-4 text-gray-700 min-h-[80px]"
                ></div>
              </div>
            </div>

            <!-- Disclaimer -->
            <div
              class="text-xs border border-gray-300 bg-white rounded-md px-3 py-2"
            >
              <span class="font-semibold text-red-600">⚠ DISCLAIMER:</span>
              <span class="text-gray-700">
                This app is designed to assist in identifying possible skin
                conditions but is not a substitute for professional medical
                advice. Always consult a qualified healthcare provider.
              </span>
            </div>
          </div>
        </transition>
      </div>
    </div>

    <!-- Crop Modal -->
    <transition name="scale-fade">
      <div
        v-if="showCropper"
        class="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center z-50 px-3"
      >
        <div
          class="relative bg-gradient-to-b from-white to-gray-50 rounded-2xl shadow-2xl border border-gray-200 w-full max-w-[95vw] sm:max-w-[600px] max-h-[80vh] flex flex-col items-center p-5 sm:p-8 space-y-5"
        >
          <!-- Header -->
          <div class="w-full flex justify-between items-center">
            <h2 class="font-extrabold text-lg sm:text-xl text-gray-800">
              Crop Your Image
            </h2>
            <button
              @click="cancelCrop"
              class="text-gray-500 hover:text-gray-700 transition text-lg font-bold"
            >
              ✕
            </button>
          </div>

          <!-- Cropper Preview -->
          <div
            class="w-full flex-1 flex justify-center items-center overflow-hidden rounded-xl bg-gray-100 border border-gray-200 shadow-inner"
          >
            <img
              id="cropperImage"
              :src="tempImage"
              class="max-h-[55vh] sm:max-h-[60vh] w-auto object-contain"
            />
          </div>

          <!-- Footer Actions -->
          <div class="flex w-full justify-end space-x-3">
            <button
              @click="cancelCrop"
              class="px-5 py-2 bg-gray-200 text-gray-700 rounded-lg shadow hover:bg-gray-300 transition font-medium"
            >
              Cancel
            </button>
            <button
              @click="confirmCrop"
              class="px-5 py-2 bg-gradient-to-r from-[#0e67f6] to-indigo-600 text-white rounded-lg shadow hover:shadow-blue-400/50 hover:scale-105 transition font-medium"
            >
              Confirm
            </button>
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<style scoped>
/* Modal transition */
.scale-fade-enter-active,
.scale-fade-leave-active {
  transition: all 0.4s ease;
}
.scale-fade-enter-from,
.scale-fade-leave-to {
  opacity: 0;
  transform: scale(0.9);
}

/* Card transition (same as Guide.vue) */
.fade-slide-enter-active {
  transition: all 0.6s ease;
}
.fade-slide-enter-from {
  opacity: 0;
  transform: translateY(20px);
}
</style>
