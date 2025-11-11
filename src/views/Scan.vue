<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick, computed } from "vue";
import Cropper from "cropperjs";
import "cropperjs/dist/cropper.min.css";
import axios from "axios";
import { supabase } from "@/supabase";
import { jsPDF } from "jspdf";
import logoSrc from "@/assets/Logo(BlackAi).jpg";

const showCard = ref(false);
const showResults = ref(false);
const isCameraOn = ref(false);
const videoRef = ref(null);
const fileInputRef = ref(null);
const uploadedImage = ref(null);
const tempImage = ref(null);
const showCropper = ref(false);
const isLoading = ref(false);
const skinConditions = ref([]);
const selectedDisease = ref(null);

let cropperInstance = null;
let stream = null;

const predictions = ref(null);
const selectedFile = ref(null);

// Floating camera guidance modal message
const cameraHint = ref("");
const hintColor = ref("bg-gray-700");
let hintInterval = null;

// Tooltip states for mobile
const tooltipStates = ref({
  howToUse: false,
  disclaimer: false
});

const isMobile = ref(window.innerWidth <= 950);

// Toggle tooltip on mobile
const toggleTooltip = (tooltip) => {
  if (!isMobile.value) return;
  tooltipStates.value[tooltip] = !tooltipStates.value[tooltip];
  // Close other tooltip
  Object.keys(tooltipStates.value).forEach(key => {
    if (key !== tooltip) tooltipStates.value[key] = false;
  });
};

// Close tooltips when clicking outside
const handleClickOutside = (event) => {
  if (!isMobile.value) return;
  const tooltipButtons = document.querySelectorAll('.floating-info button');
  const tooltipContents = document.querySelectorAll('.floating-info .group > div');
  
  let clickedInside = false;
  tooltipButtons.forEach(btn => {
    if (btn.contains(event.target)) clickedInside = true;
  });
  tooltipContents.forEach(content => {
    if (content.contains(event.target)) clickedInside = true;
  });
  
  if (!clickedInside) {
    Object.keys(tooltipStates.value).forEach(key => {
      tooltipStates.value[key] = false;
    });
  }
};

// Update isMobile on resize
const handleResize = () => {
  isMobile.value = window.innerWidth <= 950;
  if (!isMobile.value) {
    Object.keys(tooltipStates.value).forEach(key => {
      tooltipStates.value[key] = false;
    });
  }
};

// Camera
const startCamera = async () => {
  try {
    uploadedImage.value = null;
    selectedFile.value = null;
    stream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: "user" },
    });
    if (videoRef.value) videoRef.value.srcObject = stream;
    isCameraOn.value = true;
    startCameraHint();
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
  stopCameraHint();
  if (!selectedFile.value) {
    uploadedImage.value = null;
  }
};

// Floating Camera Hint Logic
const startCameraHint = () => {
  stopCameraHint();
  const canvas = document.createElement("canvas");
  const ctx = canvas.getContext("2d");

  hintInterval = setInterval(() => {
    if (!videoRef.value || videoRef.value.readyState < 2) return;
    const w = videoRef.value.videoWidth;
    const h = videoRef.value.videoHeight;
    if (!w || !h) return;

    canvas.width = w;
    canvas.height = h;
    ctx.drawImage(videoRef.value, 0, 0, w, h);
    const frame = ctx.getImageData(0, 0, w, h);
    const data = frame.data;

    let brightness = 0;
    let skinCount = 0;

    for (let i = 0; i < data.length; i += 4) {
      const r = data[i];
      const g = data[i + 1];
      const b = data[i + 2];
      const gray = (r + g + b) / 3;
      brightness += gray;
      const isSkin =
        r > 90 &&
        g > 40 &&
        b > 20 &&
        r > b &&
        r - g > 15 &&
        !(r > 230 && g > 230 && b > 230);
      if (isSkin) skinCount++;
    }

    const mean = brightness / (data.length / 4);
    const skinRatio = (skinCount / (data.length / 4)) * 100;
    let sumSq = 0;
    for (let i = 0; i < data.length; i += 4) {
      const gray = (data[i] + data[i + 1] + data[i + 2]) / 3;
      sumSq += (gray - mean) ** 2;
    }
    const contrast = Math.sqrt(sumSq / (data.length / 4));

    if (mean < 60) {
      cameraHint.value = "Too dark. Move to better lighting.";
      hintColor.value = "bg-red-600/80";
    } else if (mean > 200) {
      cameraHint.value = "Too bright. Reduce glare or light.";
      hintColor.value = "bg-yellow-500/80";
    } else if (contrast < 20) {
      cameraHint.value = "Blurry image. Hold steady and refocus.";
      hintColor.value = "bg-red-600/80";
    } else if (skinRatio < 90) {
      cameraHint.value = "Too far. Move closer until skin fills view.";
      hintColor.value = "bg-yellow-500/80";
    } else if (skinRatio > 98) {
      cameraHint.value = "Too close. Move camera back slightly.";
      hintColor.value = "bg-yellow-500/80";
    } else {
      cameraHint.value = "Good image. Keep steady.";
      hintColor.value = "bg-green-600/80";
    }
  }, 100);
};

const stopCameraHint = () => {
  if (hintInterval) clearInterval(hintInterval);
  hintInterval = null;
  cameraHint.value = "";
  hintColor.value = "bg-gray-700";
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
        const file = new File([blob], "camera_snapshot.png", {
          type: "image/png",
        });
        resolve(file);
      } else resolve(null);
    }, "image/png");
  });
};

// ================================
// Upload + Cropper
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


// Predict + Save
const canPredict = computed(() => {
  return (isCameraOn.value || uploadedImage.value !== null) && !isLoading.value;
});

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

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
    const res = await axios.post(`${API_BASE_URL}/predict`, formData,
    { 
      headers: { "Content-Type": "multipart/form-data" }, 
    }); predictions.value = res.data;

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

onMounted(() => {
  setTimeout(() => (showCard.value = true), 300);
  window.addEventListener('click', handleClickOutside);
  window.addEventListener('resize', handleResize);
});

onBeforeUnmount(() => {
  stopCamera();
  stopCameraHint();
  if (cropperInstance) cropperInstance.destroy();
  document.body.style.overflow = "";
  window.removeEventListener('click', handleClickOutside);
  window.removeEventListener('resize', handleResize);
});

// Load your JSON data
onMounted(async () => {
  try {
    const res = await fetch("/data.json");
    const data = await res.json();
    skinConditions.value = data.skinConditions;
    console.log("✅ Skin conditions loaded:", skinConditions.value);
  } catch (err) {
    console.error("Error loading JSON:", err);
  }
});

// Function to open modal with correct disease info
function openDetails(diseaseLabel) {
  const match = skinConditions.value.find(
    (d) => d.name.toLowerCase() == diseaseLabel.toLowerCase()
  );

  if (match) {
    selectedDisease.value = match;
  } else {
    console.warn("No match found for:", diseaseLabel);
  }
}

// Function to close modal
function closeDetails() {
  selectedDisease.value = null;
}

const printResults = () => {
  if (!predictions.value) {
    alert("No results available to print!");
    return;
  }

  const pdf = new jsPDF({
    orientation: "portrait",
    unit: "mm",
    format: "a4",
  });

  let y = 20;

  const logo = new Image();
  logo.src = logoSrc;

  // 🧩 Handle logo load error
  logo.onerror = () => {
    console.error("Logo failed to load, continuing without it.");
    addResultsSection(pdf, y + 10);
  };

  // 🧩 Handle logo load success
  logo.onload = () => {
    const logoWidth = 55;
    const logoHeight = 25;
    const logoX = 20;
    const logoY = y - 8;

    // 🖼️ Add logo image
    pdf.addImage(logo, "JPEG", logoX, logoY, logoWidth, logoHeight);

    // 🧾 Title and header setup
    pdf.setFont("helvetica", "bold");
    pdf.setTextColor(0, 51, 153);
    pdf.setFontSize(18);

    const title = "DermAI Results & Analysis";
    const pageWidth = pdf.internal.pageSize.getWidth();
    const textWidth = pdf.getTextWidth(title);
    const titleX = pageWidth - textWidth - 20;

    pdf.text(title, titleX, y);

    y += 10;

    pdf.setFont("helvetica", "normal");
    pdf.setFontSize(12);
    pdf.setTextColor(0, 0, 0);

    const date = new Date().toLocaleString();
    const dateWidth = pdf.getTextWidth(`Generated on: ${date}`);
    const dateX = pageWidth - dateWidth - 20;

    pdf.text(`Generated on: ${date}`, dateX, y);
    y += 10;

    pdf.setDrawColor(100, 149, 237);
    pdf.line(20, y, 190, y);
    y += 10;

    pdf.setFont("helvetica", "italic");
    pdf.text("Model: YOLO + EfficientNet Fusion (Top 3 Predictions)", 20, y);
    y += 12;

    // 🧩 Handle uploaded image
    if (uploadedImage.value) {
      const img = new Image();
      img.src = uploadedImage.value;

      img.onload = () => {
        try {
          const imgWidth = 90;
          const imgHeight = 90;
          const x = (210 - imgWidth) / 2;
          pdf.addImage(img, "PNG", x, y, imgWidth, imgHeight);
          y += imgHeight + 10;
          addResultsSection(pdf, y);
        } catch (error) {
          console.error("Failed to add uploaded image:", error);
          addResultsSection(pdf, y);
        }
      };

      img.onerror = (err) => {
        console.error("Uploaded image failed to load:", err);
        addResultsSection(pdf, y);
      };
    } else {
      addResultsSection(pdf, y);
    }
  };

  // 🧩 Function for adding text sections
  function addResultsSection(pdf, yStart) {
    let y = yStart;

    pdf.setFont("helvetica", "bold");
    pdf.setTextColor(0, 51, 153);
    pdf.text("Top Predictions:", 20, y);
    y += 8;

    pdf.setFont("helvetica", "bold");
    pdf.setTextColor(0, 51, 153);
    pdf.text(`TOP 1: ${predictions.value.top1.fused.label}`, 25, y);
    y += 6;

    pdf.setFont("helvetica", "normal");
    pdf.setTextColor(0, 0, 0);
    pdf.text(
      `YOLO: ${predictions.value.top1.yolo.label} (${(
        predictions.value.top1.yolo.confidence * 100
      ).toFixed(1)}%)`,
      30,
      y
    );
    y += 6;
    pdf.text(
      `EffNet: ${predictions.value.top1.effnet.label} (${(
        predictions.value.top1.effnet.confidence * 100
      ).toFixed(1)}%)`,
      30,
      y
    );
    y += 6;
    pdf.text(
      `Fused: ${predictions.value.top1.fused.label} (${(
        predictions.value.top1.fused.confidence * 100
      ).toFixed(1)}%)`,
      30,
      y
    );
    y += 10;

    if (predictions.value.top2) {
      pdf.setFont("helvetica", "bold");
      pdf.setTextColor(0, 51, 153);
      pdf.text(`TOP 2: ${predictions.value.top2.label}`, 25, y);
      y += 6;
      pdf.setFont("helvetica", "normal");
      pdf.setTextColor(0, 0, 0);
      pdf.text(
        `Confidence: ${(predictions.value.top2.confidence * 100).toFixed(1)}%`,
        30,
        y
      );
      y += 10;
    }

    if (predictions.value.top3) {
      pdf.setFont("helvetica", "bold");
      pdf.setTextColor(0, 51, 153);
      pdf.text(`TOP 3: ${predictions.value.top3.label}`, 25, y);
      y += 6;
      pdf.setFont("helvetica", "normal");
      pdf.setTextColor(0, 0, 0);
      pdf.text(
        `Confidence: ${(predictions.value.top3.confidence * 100).toFixed(1)}%`,
        30,
        y
      );
      y += 10;
    }

    pdf.setDrawColor(200, 200, 200);
    pdf.line(20, y, 190, y);
    y += 10;

    pdf.setFont("helvetica", "italic");
    pdf.setTextColor(150, 0, 0);
    pdf.text(
      "Disclaimer: Derm-AI assists in identifying possible skin conditions but is not a substitute for medical advice.",
      20,
      y,
      { maxWidth: 170 }
    );

    pdf.save(`DermAI_Results_${Date.now()}.pdf`);
  }
};


</script>


<template>
  <!-- DermAI Scan Page -->
  <div
    class="relative flex items-center justify-center min-h-screen bg-gradient-to-b from-white to-blue-50 overflow-hidden px-4 sm:px-6 py-10"
  >
    <!-- Background Blur Circles -->
    <div
      class="absolute top-10 left-10 w-40 h-40 bg-blue-200/30 rounded-full blur-3xl"
    ></div>
    <div
      class="absolute bottom-12 right-12 w-48 h-48 bg-blue-300/20 rounded-full blur-3xl"
    ></div>

    <div
      class="fixed md:top-[90px] top-[110px] right-4 sm:right-6 flex flex-col space-y-3 z-40 pointer-events-auto floating-info"
    >
      <!-- How to Use -->
      <div class="relative group" @click="toggleTooltip('howToUse')">
        <button
          class="w-10 h-10 bg-gradient-to-r from-blue-600 to-blue-400 text-white rounded-2xl shadow-md flex items-center justify-center hover:scale-105 hover:shadow-blue-400/50 transition"
          title="How to Use"
        >
          <svg
            xmlns="http://www.w3.org/2000/svg"
            class="h-5 w-5"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M13 16h-1v-4h-1m1-4h.01M12 9h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
            />
          </svg>
        </button>
        <!-- Tooltip -->
        <div
          :class="['absolute flex flex-col bg-white text-gray-800 text-sm sm:text-base border border-gray-200 rounded-2xl shadow-2xl p-5 w-80 right-12 top-0 transition-opacity duration-300 z-30', {
            'hidden opacity-0 group-hover:flex group-hover:opacity-100': !isMobile,
            'tooltip-visible': tooltipStates.howToUse && isMobile
          }]"
        >
          <h3 class="text-blue-600 font-bold text-lg mb-2">How to Use Derm-AI</h3>
          <p class="leading-relaxed text-gray-700">
            1. Click <b>Start Camera</b> to capture your skin.<br />
            2. Or click <b>Choose File</b> to upload an image.<br />
            3. Then click <b>Predict Image</b> to analyze your results.<br /><br />
            For best accuracy, use clear and well-lit photos.
          </p>
        </div>
      </div>

      <!-- Disclaimer -->
      <div class="relative group" @click="toggleTooltip('disclaimer')">
        <button
          class="w-10 h-10 bg-gradient-to-r from-red-500 to-red-600 text-white rounded-2xl shadow-md flex items-center justify-center hover:scale-105 hover:shadow-red-400/50 transition"
          title="Disclaimer"
        >
          <svg
            xmlns="http://www.w3.org/2000/svg"
            class="h-5 w-5"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
            />
          </svg>
        </button>
        <!-- Tooltip -->
        <div
          :class="['absolute flex flex-col bg-white text-gray-800 text-sm sm:text-base border border-gray-200 rounded-2xl shadow-2xl p-5 w-96 right-12 top-0 transition-opacity duration-300 z-30', {
            'hidden opacity-0 group-hover:flex group-hover:opacity-100': !isMobile,
            'tooltip-visible': tooltipStates.disclaimer && isMobile
          }]"
        >
          <h3 class="text-red-600 font-bold text-lg mb-2">Important Notice</h3>
          <p class="leading-relaxed text-gray-700">
            Derm-AI is for educational and awareness purposes only. It is not a replacement for diagnosis or treatment by a licensed dermatologist.
          </p>
        </div>
      </div>
    </div>



    <!-- Main Content -->
    <div class="w-full flex flex-col items-center pb-10 z-5 overflow-hidden">
      <div
        class="relative w-full max-w-[1300px] mx-auto flex flex-col lg:flex-row items-stretch justify-center gap-8 transition duration-300"
        :class="{ 'blur-sm opacity-70': showCropper }"
      >

        <!-- Scanner Card -->

        <transition name="fade-slide" appear>
          <div
            v-if="showCard"
            class="relative shrink-0 w-full sm:w-[480px] bg-white rounded-2xl shadow-xl border border-blue-100/50 p-6 sm:p-8 flex flex-col items-center justify-between space-y-6 hover:scale-[1.01] hover:shadow-2xl transition-all duration-300"
          >
            <!-- Logo -->
            <div class="flex items-center space-x-1 mb-0.5">
              <span
                class="text-3xl sm:text-4xl font-extrabold text-blue-700 border-b-4 border-blue-700 pr-1"
              >
                Derm
              </span>
              <span class="text-3xl sm:text-4xl font-extrabold text-gray-800">
                AI
              </span>
            </div>

            <!-- Title -->
            <div class="text-center space-y-1">
              <h2 class="text-lg sm:text-2xl font-extrabold text-blue-700">
                AI-Powered Skin Analysis
              </h2>
              <p class="text-sm sm:text-base text-gray-600">
                Use your camera or upload a photo to begin
              </p>
            </div>

            <!-- Camera & Upload Buttons -->
            <div
              class="flex flex-row flex-wrap justify-center items-center gap-4 w-full mt-1"
            >
              <!-- Start/Stop Camera -->
              <button
                @click="isCameraOn ? stopCamera() : startCamera()"
                :disabled="isLoading"
                :class="[
                  'w-full sm:w-[48%] py-2 rounded-full font-semibold shadow-lg flex items-center justify-center space-x-2 text-sm sm:text-base transition-all duration-300',
                  isLoading
                    ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                    : isCameraOn
                    ? 'bg-gradient-to-r from-red-500 to-red-600 text-white hover:scale-105 hover:shadow-red-400/50'
                    : 'bg-gradient-to-r from-blue-600 to-blue-400 text-white hover:scale-105 hover:shadow-blue-400/50',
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
                  <circle cx="12" cy="13" r="4" stroke-width="2" />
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

              <!-- Upload Button -->
              <label
                for="fileInput"
                :class="[
                  'w-full sm:w-[48%] py-2 rounded-full font-semibold shadow-lg flex items-center justify-center space-x-2 text-sm sm:text-base transition-all duration-300 cursor-pointer',
                  isLoading
                    ? 'bg-gray-300 text-gray-400 cursor-not-allowed'
                    : 'bg-gradient-to-r from-blue-600 to-blue-400 text-white hover:scale-105 hover:shadow-blue-400/50',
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

            <!-- Camera or Image Preview -->
            <div
              class="relative w-full h-[220px] sm:h-[240px] border-2 border-dashed border-blue-200 rounded-2xl bg-blue-50 flex items-center justify-center overflow-hidden shadow-inner mt-4"
            >
              <video
                v-show="isCameraOn"
                ref="videoRef"
                autoplay
                playsinline
                muted
                class="w-full h-full object-cover rounded-2xl"
              ></video>

              <!-- Floating Hint -->
              <div
                v-if="isCameraOn && cameraHint"
                class="absolute inset-0 flex items-center justify-center pointer-events-none"
              >
                <div
                  :class="[
                    'text-white px-4 py-2 rounded-full text-sm sm:text-base font-medium shadow-lg transition-all duration-300',
                    hintColor,
                  ]"
                >
                  {{ cameraHint }}
                </div>
              </div>

              <img
                v-if="uploadedImage && !isCameraOn"
                :src="uploadedImage"
                alt="Uploaded Preview"
                class="w-full h-full object-contain rounded-2xl"
              />

              <div
                v-show="!isCameraOn && !uploadedImage"
                class="text-gray-400 italic text-sm"
              >
                📷 Ready
              </div>
            </div>

            <!-- Predict Button -->
            <button
              @click="sendToBackend"
              :disabled="!canPredict || isLoading"
              :class="[
                'w-full sm:w-2/3 py-2 mt-4 rounded-full font-semibold shadow-lg flex items-center justify-center space-x-2 text-sm sm:text-base',
                !canPredict || isLoading
                  ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                  : 'bg-gradient-to-r from-blue-600 to-blue-400 text-white hover:scale-105 hover:shadow-blue-400/50',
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

 
        <!-- Loading Section -->

        <transition name="fade-slide" appear>
          <div
            v-if="isLoading"
            class="flex-1 flex flex-col items-center justify-center bg-white rounded-2xl shadow-xl border border-blue-100/50 p-8 backdrop-blur-md"
          >
            <div class="loader-dots mb-4"></div>
            <p class="text-blue-700 font-medium">Analyzing your image...</p>
          </div>
        </transition>


        <!-- Results Section -->

<transition name="fade-slide" appear>
  <div
    v-if="showResults && predictions"
    class="flex-[1.2] bg-white rounded-2xl shadow-xl border border-blue-100/50 flex flex-col justify-between p-5 sm:p-7 space-y-5 hover:shadow-2xl transition-all duration-300"
  >
<div class="flex items-center justify-between">
  <!-- Left: Title and Subtitle -->
  <div class="text-left space-y-1">
    <h2 class="text-lg sm:text-2xl font-extrabold text-blue-700">
      Results & Analysis
    </h2>
    <p class="text-xs sm:text-sm text-gray-600">
      YOLO + EfficientNet Fusion (Top 3)
    </p>
  </div>

  <!-- Right: Print Button -->
  <button
    @click="printResults"
    class="text-sm sm:text-base font-semibold text-white bg-blue-700 px-4 py-2 rounded-lg shadow hover:bg-blue-800 transition-all duration-200"
  >
    Print Result
  </button>
</div>

    <!-- Results Cards -->
<div id="results-section"class="flex flex-col gap-4 flex-1">
  <!-- Top 1 Card -->
  <div
    class="flex flex-col justify-between border-blue-500 border-5 bg-blue-50 p-4 rounded-xl shadow-lg h-50"
  >
    <div>
      <div class="text-lg font-bold text-blue-800 mb-2">TOP 1</div>
      <div class="text-sm text-blue-700 font-bold">
        <strong>Fused:</strong> {{ predictions.top1.fused.label }} ({{
          (predictions.top1.fused.confidence * 100).toFixed(1)
        }}%)
      </div>  
      <div class="text-sm text-gray-700 mb-1">
        <strong>EffNet:</strong> {{ predictions.top1.effnet.label }} ({{
          (predictions.top1.effnet.confidence * 100).toFixed(1)
        }}%)
      </div>
      <div class="text-sm text-gray-700 mb-1">
        <strong>YOLO:</strong> {{ predictions.top1.yolo.label }} ({{
          (predictions.top1.yolo.confidence * 100).toFixed(1)
        }}%)
      </div> 
    </div>

    <!-- Footer Button -->
    <div class="mt-4 flex justify-end border-t border-blue-200 pt-2 ">
      <button
        @click="openDetails(predictions.top1.fused.label)"
        class="text-sm font-semibold text-blue-800 px-4 py-1.5 rounded-lg hover:bg-blue-700 hover:text-white transition-all duration-200"
      >
        View Details
      </button>
    </div>
  </div>

  <!-- Top 2 Card -->
  <div
    v-if="predictions.top2"
    class="flex flex-col justify-between border-3 border-blue-400 bg-blue-50 p-4 rounded-xl shadow-md h-40"
  >
    <div>
      <div class="text-md font-bold text-blue-700 mb-2">TOP 2</div>
      <div class="text-sm text-gray-700">
        {{ predictions.top2.label }}
        ({{ (predictions.top2.confidence * 100).toFixed(1) }}%)
      </div>
    </div>

    <!-- Footer Button -->
    <div class="mt-4 flex justify-end border-t border-blue-200 pt-2">
      <button
        @click="openDetails(predictions.top2.label)"
        class="text-sm font-semibold text-blue-800 px-4 py-1.5 rounded-lg hover:bg-blue-700 hover:text-white transition-all duration-200"
      >
        View Details
      </button>
    </div>
  </div>

  <!-- Top 3 Card -->
  <div
    v-if="predictions.top3"
    class="flex flex-col justify-between border-2 border-blue-300 bg-blue-50 p-4 rounded-xl shadow-sm h-35"
  >
    <div>
      <div class="text-md font-bold text-blue-600 mb-2">TOP 3</div>
      <div class="text-sm text-gray-700">
        {{ predictions.top3.label }}
        ({{ (predictions.top3.confidence * 100).toFixed(1) }}%)
      </div>
    </div>

    <!-- Footer Button -->
    <div class="mt-4 flex justify-end border-t border-blue-200 pt-2">
      <button
        @click="openDetails(predictions.top3.label)"
        class="text-sm font-semibold text-blue-800 px-4 py-1.5 rounded-lg hover:bg-blue-700 hover:text-white transition-all duration-200"
      >
        View Details
      </button>
    </div>
  </div>
</div>


    <!-- Disclaimer -->
    <div
      class="text-xs border border-blue-100 bg-blue-50 rounded-xl px-3 py-2 text-gray-700"
    >
      <span class="font-semibold text-red-600">DISCLAIMER:</span>
      Derm-AI assists in identifying possible skin conditions but is not a
      substitute for professional medical advice.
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
          class="relative bg-white rounded-2xl shadow-2xl border border-blue-100 w-full max-w-[600px] max-h-[80vh] flex flex-col items-center p-6 sm:p-8 space-y-5"
        >
          <div class="w-full flex justify-between items-center">
            <h2 class="font-extrabold text-lg sm:text-xl text-blue-700">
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

          <div
            class="w-full flex-1 flex justify-center items-center overflow-hidden rounded-xl bg-blue-50 border border-blue-200 shadow-inner"
          >
            <img
              id="cropperImage"
              :src="tempImage"
              class="max-h-[60vh] w-auto object-contain"
            />
          </div>

          <div class="flex w-full justify-end space-x-3">
            <button
              @click="cancelCrop"
              :disabled="isLoading"
              class="px-5 py-2 bg-gray-200 text-gray-700 rounded-full hover:bg-gray-300 disabled:opacity-50"
            >
              Cancel
            </button>
            <button
              @click="confirmCrop"
              :disabled="isLoading"
              class="px-5 py-2 bg-gradient-to-r from-blue-600 to-blue-400 text-white rounded-full hover:opacity-90 active:scale-95 transition disabled:opacity-50"
            >
              Confirm
            </button>
          </div>
        </div>
      </div>
    </transition>
  </div>

    <!-- Modal -->
    <div
    v-if="selectedDisease"
    class="fixed inset-0 bg-black bg-opacity-60 flex justify-center items-center z-50 p-4"
  >
    <div class="bg-white rounded-2xl max-w-3xl w-full shadow-lg overflow-y-auto max-h-[90vh] p-6 relative">
      <div class="flex mt-6 absolute top-4 right-8">
        <button
          class="bg-red-500 rounded-4xl font-bold text-lg px-4 text-white hover:bg-red-600 transition border-3 border-black opacity-80 hover:opacity-100"
          @click="closeDetails"
        >
          X
        </button>
      </div>

      <img
        :src="selectedDisease.image"
        :alt="selectedDisease.name"
        class="rounded-xl w-full h-64 object-cover mb-4"
      />

      <h2
        class="text-3xl font-bold mb-4 bg-gradient-to-r from-blue-600 to-blue-400 text-center text-white rounded-2xl p-2"
      >
        {{ selectedDisease.name }}
      </h2>

      <div class="w-full h-1 bg-blue-500 mx-auto my-3 rounded-full"></div>

      <div class="space-y-5">
        <p class="text-gray-700 mb-3 text-justify max-sm:text-sm lg:text-lg md:text-md">
          <span class="text-blue-800 text-lg font-bold max-sm:text-md lg:text-xl2 md:text-lg">Description:</span>
          {{ selectedDisease.description }}
        </p>
        <p class="text-gray-700 mb-3 text-justify max-sm:text-sm lg:text-lg md:text-md">
          <span class="text-blue-800 text-lg font-bold max-sm:text-md lg:text-xl2 md:text-lg">Cause:</span>
          {{ selectedDisease.cause }}
        </p>
        <p class="text-gray-700 mb-3 text-justify max-sm:text-sm lg:text-lg md:text-md">
          <span class="text-blue-800 text-lg font-bold max-sm:text-md lg:text-xl2 md:text-lg">Symptoms:</span>
          {{ selectedDisease.symptoms.join(', ') }}
        </p>
        <p class="text-gray-700 text-justify max-sm:text-sm lg:text-lg md:text-md">
          <span class="text-blue-800 text-lg font-bold max-sm:text-md lg:text-xl2 md:text-lg">When to Seek Help:</span>
          {{ selectedDisease.should_seek_professional }}
        </p>
        <p class="text-gray-700 text-justify max-sm:text-sm lg:text-lg md:text-md font-semibold italic">
          <span class="text-blue-800 text-lg font-bold max-sm:text-md lg:text-xl2 md:text-lg">Reference:</span>
          {{ selectedDisease.references }}
        </p>
      </div>
    </div>
  </div>
</template>

<style scoped>
/* Smooth scaling for cropper modal */
.scale-fade-enter-active,
.scale-fade-leave-active {
  transition: all 0.4s ease;
}
.scale-fade-enter-from,
.scale-fade-leave-to {
  opacity: 0;
  transform: scale(0.95);
}
.fade-slide-enter-active {
  transition: all 0.6s ease;
}
.fade-slide-enter-from {
  opacity: 0;
  transform: translateY(20px);
}
.loader-dots {
  display: flex;
  justify-content: center;
  align-items: center;
}
.loader-dots div,
.loader-dots::before,
.loader-dots::after {
  content: "";
  width: 10px;
  height: 10px;
  margin: 0 5px;
  background: linear-gradient(to right, #0e67f6, #6366f1);
  border-radius: 50%;
  animation: bounce 0.6s infinite alternate;
}
.loader-dots::before { animation-delay: 0s; }
.loader-dots div { animation-delay: 0.2s; }
.loader-dots::after { animation-delay: 0.4s; }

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

.tooltip-visible {
  display: flex !important;
  opacity: 1 !important;
  transition: opacity 0.3s ease-in-out;
}

@media (max-width: 950px) {
  .floating-info {
    top: auto !important;
    bottom: 20px !important;
    right: 20px !important;
    flex-direction: row !important;
    gap: 12px !important;
  }
  .floating-info .group > div {
    max-width: 220px;
    right: 0 !important;
    bottom: 60px !important;
    left: auto !important;
  }
  .floating-info .group > div::before {
    bottom: -8px;
    right: 24px;
    border-color: white transparent transparent transparent;
  }
}
</style>