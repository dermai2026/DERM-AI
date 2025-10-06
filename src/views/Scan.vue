<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick, computed } from "vue";
import Cropper from "cropperjs";
import "cropperjs/dist/cropper.min.css";
import axios from "axios";
import { supabase } from "@/supabase";

const showCard = ref(false);
const showResults = ref(false);
const isCameraOn = ref(false);
const videoRef = ref(null);
const fileInputRef = ref(null);
const uploadedImage = ref(null);
const tempImage = ref(null);
const showCropper = ref(false);
const isLoading = ref(false);

let cropperInstance = null;
let stream = null;

const predictions = ref(null);
const selectedFile = ref(null);

// ================================
// 🔹 Camera
// ================================
const startCamera = async () => {
  try {
    uploadedImage.value = null;
    selectedFile.value = null;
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

const captureFrame = () => {
  if (!videoRef.value) return null;
  const canvas = document.createElement("canvas");
  canvas.width = videoRef.value.videoWidth || 640;
  canvas.height = videoRef.value.videoHeight || 480;
  const ctx = canvas.getContext("2d");
  ctx.drawImage(videoRef.value, 0, 0, canvas.width, canvas.height);

  return new Promise((resolve) => {
    canvas.toBlob(
      (blob) => {
        if (blob) {
          const file = new File([blob], "camera_snapshot.png", {
            type: "image/png",
          });
          resolve(file);
        } else {
          resolve(null);
        }
      },
      "image/png"
    );
  });
};

// ================================
// 🔹 Upload + Cropper
// ================================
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

  canvas.toBlob((blob) => {
    if (blob) {
      selectedFile.value = new File([blob], "cropped.png", {
        type: "image/png",
      });
      uploadedImage.value = URL.createObjectURL(blob);
    }
  }, "image/png");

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

// ================================
// 🔹 Predict + Save
// ================================
const canPredict = computed(() => {
  return (isCameraOn.value || uploadedImage.value !== null) && !isLoading.value;
});

const sendToBackend = async () => {
  let fileToSend = selectedFile.value;

  if (isCameraOn.value) {
    fileToSend = await captureFrame();
    uploadedImage.value = URL.createObjectURL(fileToSend);
  }

  if (!fileToSend) return;

  const formData = new FormData();
  formData.append("file", fileToSend);

  try {
    isLoading.value = true;
    showResults.value = false;

    const res = await axios.post("http://127.0.0.1:8000/predict", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });

    predictions.value = res.data;

    setTimeout(() => {
      isLoading.value = false;
      showResults.value = true;
    }, 3000);

    const {
      data: { user },
    } = await supabase.auth.getUser();
    if (!user) {
      console.error("User not logged in!");
      return;
    }

    const filePath = `${user.id}/${Date.now()}_${fileToSend.name}`;
    const { error: storageError } = await supabase.storage
      .from("user-images")
      .upload(filePath, fileToSend);

    if (storageError) {
      console.error("Storage upload error:", storageError.message);
      return;
    }

    await supabase.from("images").insert({
      user_id: user.id,
      file_path: filePath,
      prediction: predictions.value,
    });
  } catch (err) {
    console.error("Backend or Supabase error:", err);
    predictions.value = null;
    isLoading.value = false;
  }
};

// ================================
// 🔹 Mount / Unmount
// ================================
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
  <!-- 🔹 Main Content -->
  <div
    class="flex items-center justify-center min-h-screen bg-gradient-to-b from-white to-blue-50 overflow-hidden px-1 pt-0 pb-10 relative"
  >
    <!-- 🔹 Floating Info Boxes (Outside Scanner Card) -->
    <div class="absolute top-6 right-6 flex flex-col space-y-3 z-50">
      <!-- How to Use -->
      <div class="relative group">
        <button
          class="w-10 h-10 bg-[#0e67f6] text-white rounded-xl shadow-md flex items-center justify-center hover:scale-105 hover:shadow-blue-400/50 transition"
          title="How to Use"
        >
          <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M13 16h-1v-4h-1m1-4h.01M12 9h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
        </button>
        <!-- Tooltip -->
        <div
          class="absolute hidden group-hover:flex flex-col bg-white text-gray-800 text-base border border-gray-300 rounded-xl shadow-2xl p-5 w-80 right-12 top-0 opacity-0 group-hover:opacity-100 transition-opacity duration-300 z-30"
        >
          <h3 class="text-[#0e67f6] font-bold text-lg mb-2">📘 How to Use Derm-AI</h3>
          <p class="leading-relaxed">
            1️⃣ Click <b>Start Camera</b> to capture your skin.<br />
            2️⃣ Or click <b>Choose File</b> to upload an image.<br />
            3️⃣ Then click <b>Predict Image</b> to analyze your results.<br /><br />
            💡 For best accuracy, use clear and well-lit photos.
          </p>
        </div>
      </div>

      <!-- Disclaimer -->
      <div class="relative group">
        <button
          class="w-10 h-10 bg-red-500 text-white rounded-xl shadow-md flex items-center justify-center hover:scale-105 hover:shadow-red-400/50 transition"
          title="Disclaimer"
        >
          <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
        </button>
        <!-- Tooltip -->
        <div
          class="absolute hidden group-hover:flex flex-col bg-white text-gray-800 text-base border border-gray-300 rounded-xl shadow-2xl p-5 w-96 right-12 top-0 opacity-0 group-hover:opacity-100 transition-opacity duration-300 z-30"
        >
          <h3 class="text-red-600 font-bold text-lg mb-2">⚠ Important Notice</h3>
          <p class="leading-relaxed">
            Derm-AI is designed for educational and early awareness purposes only.<br />
            It is <b>not a substitute</b> for consultation, diagnosis, or treatment from a licensed dermatologist.
          </p>
        </div>
      </div>
    </div>
    <div class="w-full flex flex-col items-center pb-10">
      <div
        class="w-full max-w-[1300px] mx-auto flex flex-col lg:flex-row items-stretch justify-center gap-6"
      >
        <!-- 🔹 Scanner Card -->
        <transition name="fade-slide" appear>
          <div
            v-if="showCard"
            class="relative shrink-0 w-full sm:w-[480px] bg-white/80 backdrop-blur-md rounded-2xl shadow-xl flex flex-col items-center justify-between p-5 sm:p-8 space-y-6 border border-white/40"
          >
            <!-- 🔹 Logo -->
            <div class="flex items-center space-x-1 mb-4">
              <span
                class="text-3xl sm:text-4xl font-extrabold text-[#0e67f6] border-b-4 border-[#0e67f6] pr-1"
              >
                Derm
              </span>
              <span class="text-3xl sm:text-4xl font-extrabold text-black">
                AI
              </span>
            </div>

            <!-- 🔹 Title -->
            <div class="text-center space-y-1">
              <h2 class="text-lg sm:text-2xl font-extrabold text-gray-900">
                AI-Powered Skin Analysis
              </h2>
              <p class="text-xs sm:text-sm text-gray-600">
                Use your camera or upload an image to begin
              </p>
            </div>

            <!-- 🔹 Action Buttons -->
            <div
              class="flex flex-col sm:flex-row justify-center items-center gap-3 w-full"
            >
              <!-- Start/Stop Camera -->
              <button
                @click="isCameraOn ? stopCamera() : startCamera()"
                :disabled="isLoading"
                :class="[
                  'flex-1 flex items-center justify-center space-x-2 py-2 rounded shadow-md transition font-medium text-sm sm:text-base',
                  isLoading
                    ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                    : isCameraOn
                      ? 'bg-gradient-to-r from-red-500 to-red-700 text-white hover:scale-105 hover:shadow-red-400/50'
                      : 'bg-gradient-to-r from-[#0e67f6] to-indigo-600 text-white hover:scale-105 hover:shadow-blue-400/50',
                ]"
              >
                <svg
                  v-if="!isCameraOn"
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
                <svg
                  v-else
                  xmlns="http://www.w3.org/2000/svg"
                  fill="currentColor"
                  viewBox="0 0 24 24"
                  class="h-4 w-4"
                >
                  <rect x="6" y="6" width="12" height="12" rx="2" />
                </svg>
                <span>{{ isCameraOn ? "Stop Camera" : "Start Camera" }}</span>
              </button>

              <!-- Upload File -->
              <label
                for="fileInput"
                :class="[
                  'flex-1 flex items-center justify-center space-x-2 py-2 rounded shadow-md font-medium text-sm sm:text-base cursor-pointer',
                  isLoading
                    ? 'bg-gray-300 text-gray-400 cursor-not-allowed'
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
                :disabled="isLoading"
              />
            </div>

            <!-- 🔹 Camera / Image Preview -->
            <div
              class="w-full h-[250px] sm:h-[280px] border-2 border-dashed border-gray-300 rounded-xl bg-gray-100 flex items-center justify-center overflow-hidden"
            >
              <video
                v-show="isCameraOn"
                ref="videoRef"
                autoplay
                playsinline
                muted
                class="w-full h-full object-cover rounded-xl"
              ></video>

              <img
                v-if="uploadedImage && !isCameraOn"
                :src="uploadedImage"
                alt="Uploaded Preview"
                class="w-full h-full object-contain rounded-xl"
              />

              <div
                v-show="!isCameraOn && !uploadedImage"
                class="text-gray-400 italic"
              >
                📷 Ready
              </div>
            </div>

            <!-- 🔹 Predict Button -->
            <button
              @click="sendToBackend"
              :disabled="!canPredict || isLoading"
              :class="[
                'w-full sm:w-2/3 py-2 rounded-xl font-semibold shadow-lg flex items-center justify-center space-x-2 text-sm sm:text-base',
                (!canPredict || isLoading)
                  ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                  : 'bg-gradient-to-r from-[#0e67f6] to-indigo-600 text-white hover:scale-110 hover:shadow-blue-500/50',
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

        <!-- 🔹 Loading Animation -->
        <transition name="fade-slide" appear>
          <div
            v-if="isLoading"
            class="flex-1 flex flex-col items-center justify-center bg-white/80 backdrop-blur-md rounded-2xl shadow-xl p-8 border border-white/40"
          >
            <div class="loader-dots mb-4"></div>
            <p class="text-gray-700 font-medium">
              Analyzing your image...
            </p>
          </div>
        </transition>

        <!-- 🔹 Results Section -->
        <transition name="fade-slide" appear>
          <div
            v-if="showResults && predictions"
            class="flex-1 bg-white/80 backdrop-blur-md rounded-2xl shadow-xl flex flex-col justify-between p-5 sm:p-8 space-y-6 border border-white/40"
          >
            <div class="text-left space-y-1">
              <h2 class="text-lg sm:text-2xl font-extrabold text-gray-900">
                Results & Analysis
              </h2>
              <p class="text-xs sm:text-sm text-gray-600">
                YOLO + EffNet Fusion (Top 3)
              </p>
            </div>

            <div class="space-y-4 flex-1">
              <!-- Top 1 -->
              <div class="border rounded-lg p-3 bg-white shadow-sm">
                <div class="text-sm font-semibold text-gray-800 mb-1">TOP 1</div>
                <div class="text-sm text-gray-700">
                  <strong>YOLO:</strong> {{ predictions.top1.yolo.label }}
                  ({{ (predictions.top1.yolo.confidence * 100).toFixed(1) }}%)
                </div>
                <div class="text-sm text-gray-700">
                  <strong>EffNet:</strong> {{ predictions.top1.effnet.label }}
                  ({{ (predictions.top1.effnet.confidence * 100).toFixed(1) }}%)
                </div>
                <div class="text-sm text-indigo-700 font-bold">
                  <strong>Fused:</strong> {{ predictions.top1.fused.label }}
                  ({{ (predictions.top1.fused.confidence * 100).toFixed(1) }}%)
                </div>
              </div>

              <!-- Top 2 -->
              <div
                v-if="predictions.top2"
                class="border rounded-lg p-3 bg-white shadow-sm"
              >
                <div class="text-sm font-semibold text-gray-800">TOP 2</div>
                {{ predictions.top2.label }}
                ({{ (predictions.top2.confidence * 100).toFixed(1) }}%)
              </div>

              <!-- Top 3 -->
              <div
                v-if="predictions.top3"
                class="border rounded-lg p-3 bg-white shadow-sm"
              >
                <div class="text-sm font-semibold text-gray-800">TOP 3</div>
                {{ predictions.top3.label }}
                ({{ (predictions.top3.confidence * 100).toFixed(1) }}%)
              </div>
            </div>

            <!-- Disclaimer -->
            <div
              class="text-xs border border-gray-300 bg-white rounded-md px-3 py-2"
            >
              <span class="font-semibold text-red-600">⚠ DISCLAIMER:</span>
              <span class="text-gray-700">
                This app assists in identifying possible skin conditions but is
                not a substitute for professional medical advice.
              </span>
            </div>
          </div>
        </transition>
      </div>
    </div>

    <!-- 🔹 Crop Modal -->
    <transition name="scale-fade">
      <div
        v-if="showCropper"
        class="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center z-50 px-3"
      >
        <div
          class="relative bg-white rounded-2xl shadow-2xl border w-full max-w-[600px] max-h-[80vh] flex flex-col items-center p-5 sm:p-8 space-y-5"
        >
          <!-- Header -->
          <div class="w-full flex justify-between items-center">
            <h2 class="font-extrabold text-lg sm:text-xl text-gray-800">
              Crop Your Image
            </h2>
            <button
              @click="cancelCrop"
              :disabled="isLoading"
              class="text-gray-500 hover:text-gray-700 text-lg font-bold disabled:opacity-50"
            >
              ✕
            </button>
          </div>

          <!-- Cropper Image -->
          <div
            class="w-full flex-1 flex justify-center items-center overflow-hidden rounded-xl bg-gray-100 border"
          >
            <img
              id="cropperImage"
              :src="tempImage"
              class="max-h-[60vh] w-auto object-contain"
            />
          </div>

          <!-- Footer Buttons -->
          <div class="flex w-full justify-end space-x-3">
            <button
              @click="cancelCrop"
              :disabled="isLoading"
              class="px-5 py-2 bg-gray-200 text-gray-700 rounded-lg disabled:opacity-50"
            >
              Cancel
            </button>
            <button
              @click="confirmCrop"
              :disabled="isLoading"
              class="px-5 py-2 bg-gradient-to-r from-[#0e67f6] to-indigo-600 text-white rounded-lg disabled:opacity-50"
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
.group:hover .group-hover\:flex {
  display: flex !important;
  animation: fadeSlideIn 0.25s ease-out;
}
@keyframes fadeSlideIn {
  from {
    opacity: 0;
    transform: translateY(-4px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* Loader */
.loader-dots {
  display: flex;
  justify-content: center;
  align-items: center;
}
.loader-dots::before,
.loader-dots::after,
.loader-dots div {
  content: "";
  width: 10px;
  height: 10px;
  margin: 0 5px;
  background: linear-gradient(to right, #0e67f6, #6366f1);
  border-radius: 50%;
  animation: bounce 0.6s infinite alternate;
}
.loader-dots::after {
  animation-delay: 0.2s;
}
.loader-dots div {
  animation-delay: 0.4s;
}
@keyframes bounce {
  from {
    transform: translateY(0);
    opacity: 0.7;
  }
  to {
    transform: translateY(-12px);
    opacity: 1;
  }
}
</style>
