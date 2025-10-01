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
    canvas.toBlob((blob) => {
      if (blob) {
        const file = new File([blob], "camera_snapshot.png", { type: "image/png" });
        resolve(file);
      } else {
        resolve(null);
      }
    }, "image/png");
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
      selectedFile.value = new File([blob], "cropped.png", { type: "image/png" });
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
  return isCameraOn.value || uploadedImage.value !== null;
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
    // Step 1: Prediction
    const res = await axios.post("http://localhost:8000/predict", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    predictions.value = res.data;
    showResults.value = true;

    // Step 2: Upload to Supabase
    const { data: { user } } = await supabase.auth.getUser();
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

    // Step 3: Insert metadata (only file_path + prediction)
    await supabase.from("images").insert({
      user_id: user.id,
      file_path: filePath,
      prediction: predictions.value,
    });

    console.log("Image + prediction saved to Supabase!");
  } catch (err) {
    console.error("Backend or Supabase error:", err);
    predictions.value = null;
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
  <div
    class="flex items-center justify-center h-[90.5dvh] bg-gradient-to-b from-white to-blue-50 overflow-hidden px-2 pt-5"
  >
    <div class="w-full flex flex-col items-center scale-95 sm:scale-100">
      <div
        class="w-full max-w-[1300px] flex flex-col lg:flex-row items-stretch justify-center gap-6"
      >
        <!-- Scanner Card -->
        <transition name="fade-slide" appear>
          <div
            v-if="showCard"
            class="relative shrink-0 w-full sm:w-[480px] bg-white/80 backdrop-blur-md rounded-2xl shadow-xl flex flex-col items-center justify-between p-5 sm:p-8 space-y-6 border border-white/40"
          >
            <!-- Logo -->
            <div class="absolute -top-10 -left-2 flex items-center space-x-1">
              <span
                class="text-3xl sm:text-4xl font-extrabold text-[#0e67f6] border-b-4 border-[#0e67f6] pr-1"
              >Derm</span>
              <span class="text-3xl sm:text-4xl font-extrabold text-black">AI</span>
            </div>

            <!-- Title -->
            <div class="text-center space-y-1 mt-4">
              <h2 class="text-lg sm:text-2xl font-extrabold text-gray-900 tracking-wide">
                AI-Powered Skin Analysis
              </h2>
              <p class="text-xs sm:text-sm text-gray-600">
                Use your camera or upload an image to begin
              </p>
            </div>

            <!-- Buttons -->
            <div class="flex w-full flex-col sm:flex-row sm:space-x-3 space-y-2 sm:space-y-0">
              <button @click="startCamera" :disabled="isCameraOn"
                :class="['flex-1 py-2 rounded-full shadow-md font-medium',
                isCameraOn ? 'bg-gray-300 text-gray-500 cursor-not-allowed' :
                'bg-gradient-to-r from-[#0e67f6] to-indigo-600 text-white hover:scale-105 hover:shadow-blue-400/50']">
                Start Camera
              </button>

              <button @click="stopCamera" :disabled="!isCameraOn"
                :class="['flex-1 py-2 rounded-full shadow-md font-medium',
                !isCameraOn ? 'bg-gray-200 text-gray-400 cursor-not-allowed' :
                'bg-gray-200 text-gray-700 hover:scale-105 hover:shadow-gray-400/40 hover:bg-gray-300']">
                Stop Camera
              </button>

              <label for="fileInput"
                class="flex-1 flex items-center justify-center py-2 bg-gradient-to-r from-[#0e67f6] to-indigo-600 text-white rounded-full shadow-md cursor-pointer hover:scale-105 hover:shadow-blue-400/50 font-medium">
                Choose File
              </label>
              <input ref="fileInputRef" type="file" id="fileInput" accept="image/*" class="hidden" @change="handleFileUpload" />
            </div>

            <!-- Camera / Preview -->
            <div class="w-[280px] h-[280px] border-2 border-dashed border-gray-300 rounded-xl bg-gray-100 flex items-center justify-center overflow-hidden">
              <video v-show="isCameraOn" ref="videoRef" autoplay playsinline muted class="w-full h-full object-cover rounded-xl"></video>
              <img v-if="uploadedImage && !isCameraOn" :src="uploadedImage" alt="Uploaded Preview" class="w-full h-full object-contain rounded-xl" />
              <div v-show="!isCameraOn && !uploadedImage" class="text-gray-400 italic">📷 Ready</div>
            </div>

            <!-- Predict -->
            <button @click="sendToBackend" :disabled="!canPredict"
              :class="['w-full sm:w-2/3 py-2 rounded-full font-semibold shadow-lg',
              canPredict ? 'bg-gradient-to-r from-[#0e67f6] to-indigo-600 text-white hover:scale-110 hover:shadow-blue-500/50' :
              'bg-gray-300 text-gray-500 cursor-not-allowed']">
              Predict Image
            </button>
          </div>
        </transition>

        <!-- Results Card -->
        <transition name="fade-slide" appear>
          <div v-if="showResults && predictions"
            class="flex-1 bg-white/80 backdrop-blur-md rounded-2xl shadow-xl flex flex-col justify-between p-5 sm:p-8 space-y-6 border border-white/40">

            <div class="text-left space-y-1">
              <h2 class="text-lg sm:text-2xl font-extrabold text-gray-900">Results & Analysis</h2>
              <p class="text-xs sm:text-sm text-gray-600">YOLO + EffNet Fusion (Top 3)</p>
            </div>

            <div class="space-y-4 flex-1">
              <!-- TOP 1 -->
              <div class="border rounded-lg p-3 bg-white shadow-sm">
                <div class="text-sm font-semibold text-gray-800 mb-1">TOP 1</div>
                <div class="text-sm text-gray-700">
                  <strong>YOLO:</strong> {{ predictions.top1.yolo.label }} ({{ (predictions.top1.yolo.confidence * 100).toFixed(1) }}%)
                </div>
                <div class="text-sm text-gray-700">
                  <strong>EffNet:</strong> {{ predictions.top1.effnet.label }} ({{ (predictions.top1.effnet.confidence * 100).toFixed(1) }}%)
                </div>
                <div class="text-sm text-indigo-700 font-bold">
                  <strong>Fused:</strong> {{ predictions.top1.fused.label }} ({{ (predictions.top1.fused.confidence * 100).toFixed(1) }}%)
                </div>
              </div>

              <!-- TOP 2 -->
              <div v-if="predictions.top2" class="border rounded-lg p-3 bg-white shadow-sm">
                <div class="text-sm font-semibold text-gray-800">TOP 2</div>
                {{ predictions.top2.label }} ({{ (predictions.top2.confidence * 100).toFixed(1) }}%)
              </div>

              <!-- TOP 3 -->
              <div v-if="predictions.top3" class="border rounded-lg p-3 bg-white shadow-sm">
                <div class="text-sm font-semibold text-gray-800">TOP 3</div>
                {{ predictions.top3.label }} ({{ (predictions.top3.confidence * 100).toFixed(1) }}%)
              </div>
            </div>

            <div class="text-xs border border-gray-300 bg-white rounded-md px-3 py-2">
              <span class="font-semibold text-red-600">⚠ DISCLAIMER:</span>
              <span class="text-gray-700">
                This app assists in identifying possible skin conditions but is not a substitute for professional medical advice.
              </span>
            </div>
          </div>
        </transition>
      </div>
    </div>

    <!-- Crop Modal -->
    <transition name="scale-fade">
      <div v-if="showCropper" class="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center z-50 px-3">
        <div class="relative bg-white rounded-2xl shadow-2xl border w-full max-w-[600px] max-h-[80vh] flex flex-col items-center p-5 sm:p-8 space-y-5">
          <div class="w-full flex justify-between items-center">
            <h2 class="font-extrabold text-lg sm:text-xl text-gray-800">Crop Your Image</h2>
            <button @click="cancelCrop" class="text-gray-500 hover:text-gray-700 text-lg font-bold">✕</button>
          </div>
          <div class="w-full flex-1 flex justify-center items-center overflow-hidden rounded-xl bg-gray-100 border">
            <img id="cropperImage" :src="tempImage" class="max-h-[60vh] w-auto object-contain" />
          </div>
          <div class="flex w-full justify-end space-x-3">
            <button @click="cancelCrop" class="px-5 py-2 bg-gray-200 text-gray-700 rounded-lg">Cancel</button>
            <button @click="confirmCrop" class="px-5 py-2 bg-gradient-to-r from-[#0e67f6] to-indigo-600 text-white rounded-lg">Confirm</button>
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<style scoped>
.scale-fade-enter-active,
.scale-fade-leave-active { transition: all 0.4s ease; }
.scale-fade-enter-from,
.scale-fade-leave-to { opacity: 0; transform: scale(0.9); }
.fade-slide-enter-active { transition: all 0.6s ease; }
.fade-slide-enter-from { opacity: 0; transform: translateY(20px); }
button:disabled { cursor: not-allowed; }
</style>
