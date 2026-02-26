<script setup>
import { ref, onMounted } from "vue";
import { supabase } from "@/supabase";
import BottomNav from "../components/Footer.vue";
import { jsPDF } from "jspdf";
import logoSrc from "@/assets/Logo(BlackAi).jpg";

const images = ref([]); // Array to hold fetched images
const loading = ref(true); // Loading state
const errorMessage = ref(""); // Error message state
const deleting = ref(null); // ID of image being deleted
const selectedImage = ref(null); // Image selected for fullscreen view
const loadedImages = ref({}); // Track loaded images for fade-in effect
const showDeleteConfirm = ref(false);
const imageToDelete = ref(null);

// Print state
const showPrintConfirm = ref(false);
const imageToPrint = ref(null);

const fetchImages = async () => { //  Fetch images from Supabase
  loading.value = true;
  errorMessage.value = "";

  try {
    const {
      data: { user },
    } = await supabase.auth.getUser();

    if (!user) {
      errorMessage.value = "You must be logged in to view your gallery.";
      loading.value = false;
      return;
    }

    const { data, error } = await supabase
      .from("images")
      .select("*")
      .eq("user_id", user.id)
      .order("created_at", { ascending: false });

    if (error) throw error;

    const withUrls = await Promise.all(
      (data || []).map(async (item) => {
        if (item.file_path) {
          const { data: signed } = await supabase.storage
            .from("user-images")
            .createSignedUrl(item.file_path, 60 * 60);
          item.url = signed?.signedUrl || null;
        }
        return item;
      })
    );

    images.value = withUrls;
  } catch (err) {
    errorMessage.value = err.message;
    console.error("Fetch error:", err.message);
  } finally {
    loading.value = false;
  }
};

const confirmDelete = (img) => {
  if (deleting.value !== null) return; // Block if another deletion is in progress
  imageToDelete.value = img;
  showDeleteConfirm.value = true;
};

const deleteConfirmedImage = async () => {
  if (!imageToDelete.value) return;
  deleting.value = imageToDelete.value.id;
  showDeleteConfirm.value = false;

  try {
    const { data: { user } } = await supabase.auth.getUser();
    if (!user) return alert("Not logged in.");

    await supabase.storage.from("user-images").remove([imageToDelete.value.file_path]);
    await supabase
      .from("images")
      .delete()
      .eq("id", imageToDelete.value.id)
      .eq("user_id", user.id);

    images.value = images.value.filter((i) => i.id !== imageToDelete.value.id);
  } catch (err) {
    console.error("Delete error:", err.message);
    alert("Failed to delete: " + err.message);
  } finally {
    deleting.value = null;
    imageToDelete.value = null;
  }
};

const openImage = (img) => { // Open image in fullscreen modal
  selectedImage.value = img;
};

const closeImage = () => { // Close fullscreen modal
  selectedImage.value = null;
};

const markImageLoaded = (id) => { // Mark image as loaded for fade-in effect
  loadedImages.value[id] = true;
};

// Print functions
const confirmPrintResults = (img) => {
  imageToPrint.value = img;
  showPrintConfirm.value = true;
};

const printResults = () => {
  showPrintConfirm.value = false;

  const img = imageToPrint.value;
  if (!img || !img.prediction) return;

  const predictions = img.prediction;
  const scanDate = new Date(img.created_at).toLocaleString();

  const pdf = new jsPDF({
    orientation: "portrait",
    unit: "mm",
    format: "a4",
  });

  let y = 20;

  const logo = new Image();
  logo.src = logoSrc;

  logo.onload = () => {
    const logoWidth = 55;
    const logoHeight = 25;
    const logoX = 20;
    const logoY = y - 8;

    pdf.addImage(logo, "PNG", logoX, logoY, logoWidth, logoHeight);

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

    const generatedDate = new Date().toLocaleString();
    const dateWidth = pdf.getTextWidth(`Generated on: ${generatedDate}`);
    const dateX = pageWidth - dateWidth - 20;
    pdf.text(`Generated on: ${generatedDate}`, dateX, y);
    y += 6;

    // Scan date (original scan timestamp from gallery record)
    const scanDateWidth = pdf.getTextWidth(`Scan date: ${scanDate}`);
    const scanDateX = pageWidth - scanDateWidth - 20;
    pdf.text(`Scan date: ${scanDate}`, scanDateX, y);
    y += 8;

    pdf.setDrawColor(100, 149, 237);
    pdf.line(20, y, 190, y);
    y += 10;

    pdf.setFont("helvetica", "italic");
    pdf.text("Model: YOLO + EfficientNet Fusion (Top 3 Predictions)", 20, y);
    y += 12;

    // Try to embed the scan image
    if (img.url) {
      try {
        const scanImg = new Image();
        scanImg.crossOrigin = "anonymous";
        scanImg.src = img.url;
        scanImg.onload = () => {
          const imgWidth = 90;
          const imgHeight = 90;
          const x = (210 - imgWidth) / 2;
          pdf.addImage(scanImg, "PNG", x, y, imgWidth, imgHeight);
          y += imgHeight + 10;
          addResultsSection(pdf, y, predictions);
        };
        scanImg.onerror = () => {
          // If CORS or network blocks the image, skip it and go to results
          addResultsSection(pdf, y, predictions);
        };
        return;
      } catch (error) {
        console.error("Image failed to load:", error);
        addResultsSection(pdf, y, predictions);
      }
    } else {
      addResultsSection(pdf, y, predictions);
    }
  };

  function addResultsSection(pdf, yStart, predictions) {
    let y = yStart;

    pdf.setFont("helvetica", "bold");
    pdf.setTextColor(0, 51, 153);
    pdf.text("Top Predictions:", 20, y);
    y += 8;

    if (predictions.top1?.fused?.label) {
      pdf.setFont("helvetica", "bold");
      pdf.setTextColor(0, 51, 153);
      pdf.text(`TOP 1: ${predictions.top1.fused.label}`, 25, y);
      y += 6;

      pdf.setFont("helvetica", "bold");
      pdf.setTextColor(26, 43, 255);
      pdf.text(
        `Fused: ${predictions.top1.fused.label} (${(predictions.top1.fused.confidence * 100).toFixed(1)}%)`,
        30, y
      );
      y += 6;

      if (predictions.top1.effnet?.label) {
        pdf.setTextColor(0, 0, 0);
        pdf.setFont("helvetica", "normal");
        pdf.text(
          `EffNet: ${predictions.top1.effnet.label} (${(predictions.top1.effnet.confidence * 100).toFixed(1)}%)`,
          30, y
        );
        y += 6;
      }

      if (predictions.top1.yolo?.label) {
        pdf.setTextColor(0, 0, 0);
        pdf.setFont("helvetica", "normal");
        pdf.text(
          `YOLO: ${predictions.top1.yolo.label} (${(predictions.top1.yolo.confidence * 100).toFixed(1)}%)`,
          30, y
        );
        y += 10;
      }
    }

    if (predictions.top2?.label) {
      pdf.setFont("helvetica", "bold");
      pdf.setTextColor(0, 51, 153);
      pdf.text(`TOP 2: ${predictions.top2.label}`, 25, y);
      y += 6;
      pdf.setFont("helvetica", "normal");
      pdf.setTextColor(0, 0, 0);
      pdf.text(
        `Confidence: ${(predictions.top2.confidence * 100).toFixed(1)}%`,
        30, y
      );
      y += 10;
    }

    if (predictions.top3?.label) {
      pdf.setFont("helvetica", "bold");
      pdf.setTextColor(0, 51, 153);
      pdf.text(`TOP 3: ${predictions.top3.label}`, 25, y);
      y += 6;
      pdf.setFont("helvetica", "normal");
      pdf.setTextColor(0, 0, 0);
      pdf.text(
        `Confidence: ${(predictions.top3.confidence * 100).toFixed(1)}%`,
        30, y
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
      20, y,
      { maxWidth: 170 }
    );

    pdf.save(`DermAI_Results_${Date.now()}.pdf`);
  }
};

onMounted(fetchImages); // Fetch images when component is mounted
</script>

<template>
    <div class="relative flex flex-col items-center justify-center min-h-[90vh]
           bg-gradient-to-b from-white via-gray-100 to-gray-200
           px-4 pt-32 md:pt-12 pb-5 md:pb-12 overflow-hidden">
    <div class="w-full max-w-7xl flex flex-col items-center space-y-4 relative z-10">

      <!-- Title -->
      <div class="text-center space-y-1">
        <h1 class="text-3xl sm:text-4xl font-extrabold
                 bg-gradient-to-r from-[#0e67f6ff] to-indigo-600 bg-clip-text text-transparent">
          My Gallery
        </h1>
        <div class="w-20 h-1 bg-gradient-to-r from-[#0e67f6] to-indigo-600 rounded-full mx-auto mb-1"></div>
        <p class="text-sm text-gray-600">Review your past scans and predictions</p>
      </div>

      <!-- Loading -->
      <div v-if="loading" class="flex flex-col items-center space-y-3 py-10">
        <div class="loader-dots"></div>
        <p class="text-gray-600 font-medium">Loading your gallery...</p>
      </div>

      <!-- Error -->
      <div v-else-if="errorMessage" class="text-red-500">
        {{ errorMessage }}
      </div>

      <!-- Empty State -->
      <div v-else-if="images.length === 0" class="flex flex-col items-center justify-center py-16 px-6 text-center
               bg-white/90 rounded-2xl shadow-lg border
               border-gray-200 max-w-md mx-auto">
        <div class="text-6xl mb-4 animate-bounce">📂</div>
        <h2 class="text-xl font-bold text-gray-700 mb-2">No Uploads Yet</h2>
        <p class="text-sm text-gray-500 mb-4">
          Your past scans and predictions will appear here after you upload.
        </p>
        <router-link to="/guide" class="bg-gradient-to-r from-[#0e67f6] to-indigo-600 text-white px-5 py-2 rounded-full
                 font-medium shadow-md hover:scale-105 hover:shadow-lg transition">
          Upload a Scan
        </router-link>
      </div>

      <!-- Image Grid -->
      <transition-group name="fade-slide" tag="div" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-8 w-full">
        <div v-for="img in images" :key="img.id" class="bg-white/95 backdrop-blur-md border
                 border-gray-200 rounded-2xl shadow-xl flex flex-col
                 overflow-hidden hover:scale-[1.05] hover:shadow-gray-400/60
                 transition-all duration-300 max-w-sm mx-auto">
          <!-- Image -->
          <div class="relative w-full h-44 bg-gray-100 flex items-center justify-center">
            <div v-if="!loadedImages[img.id]" class="absolute inset-0 flex items-center justify-center bg-gray-100">
              <div class="loader-dots"></div>
            </div>
            <img v-if="img.url" :src="img.url" alt="Uploaded"
              class="w-full h-44 object-cover cursor-pointer transition-opacity duration-700" :class="{
                'opacity-0': !loadedImages[img.id],
                'opacity-100': loadedImages[img.id],
              }" @load="markImageLoaded(img.id)" @click="openImage(img)" />
          </div>

          <!-- Prediction Info -->
          <div class="p-5 flex-1 flex flex-col justify-between space-y-3">
            <p class="text-xs text-gray-400">
              {{ new Date(img.created_at).toLocaleString() }}
            </p>

            <div v-if="img.prediction" class="space-y-3">

              <!-- TOP 1 -->
              <div v-if="img.prediction.top1?.fused?.label" class="border border-blue-300 rounded-lg p-3
                       bg-gradient-to-r from-blue-50 to-blue-100 shadow-md">
                <div class="text-sm font-bold text-gray-800 mb-1">TOP 1</div>
                <div class="text-xs text-blue-700 font-semibold">
                  <strong>Fused:</strong>
                  {{ img.prediction.top1.fused.label }} ({{ (img.prediction.top1.fused.confidence * 100).toFixed(1) }}%)
                </div>
                <div v-if="img.prediction.top1.effnet?.label" class="text-xs text-gray-700">
                  <strong>EffNet:</strong>
                  {{ img.prediction.top1.effnet.label }} ({{ (img.prediction.top1.effnet.confidence * 100).toFixed(1) }}%)
                </div>
                <div v-if="img.prediction.top1.yolo?.label" class="text-xs text-gray-700">
                  <strong>YOLO:</strong>
                  {{ img.prediction.top1.yolo.label }} ({{ (img.prediction.top1.yolo.confidence * 100).toFixed(1) }}%)
                </div>
              </div>

              <!-- TOP 2 -->
              <div v-if="img.prediction.top2?.label" class="border border-blue-100 rounded-lg p-2 bg-white/80">
                <div class="text-xs font-semibold text-gray-700">TOP 2</div>
                <p class="text-xs text-gray-700">
                  {{ img.prediction.top2.label }} ({{ (img.prediction.top2.confidence * 100).toFixed(1) }}%)
                </p>
              </div>

              <!-- TOP 3 -->
              <div v-if="img.prediction.top3?.label" class="border border-blue-100 rounded-lg p-2 bg-white/80">
                <div class="text-xs font-semibold text-gray-700">TOP 3</div>
                <p class="text-xs text-gray-700">
                  {{ img.prediction.top3.label }} ({{ (img.prediction.top3.confidence * 100).toFixed(1) }}%)
                </p>
              </div>

              <!-- No valid predictions message -->
              <div v-if="!img.prediction.top1?.fused?.label && !img.prediction.top2?.label && !img.prediction.top3?.label" 
                   class="border border-gray-300 rounded-lg p-3 bg-gray-50">
                <p class="text-xs text-gray-600 italic">No prediction data available</p>
              </div>
            </div>

            <!-- Disclaimer -->
            <div class="text-[11px] border border-gray-200
                     bg-white rounded-md px-2 py-1 mt-2 shadow-sm">
              <span class="font-semibold text-red-600">DISCLAIMER:</span>
              <span class="text-gray-600">
                DermAI is not a substitute for professional medical advice.
              </span>
            </div>

            <!-- Action Buttons -->
            <div class="flex gap-2">
              <!-- Print button (only shown if prediction data exists) -->
              <button
                v-if="img.prediction"
                @click="confirmPrintResults(img)"
                class="flex-1 py-1.5 rounded-full text-sm font-semibold shadow-md transition
                       bg-gradient-to-r from-blue-600 to-blue-400 text-white hover:scale-105 hover:shadow-blue-400/50">
                Print Result
              </button>

              <!-- Delete button -->
              <button @click="confirmDelete(img)" :disabled="deleting !== null"
                :class="[
                  'flex-1 py-1.5 rounded-full text-sm font-semibold shadow-md transition',
                  deleting === img.id
                    ? 'bg-red-300 text-white cursor-wait'
                    : deleting !== null
                      ? 'bg-red-200 text-white cursor-not-allowed opacity-60'
                      : 'bg-gradient-to-r from-red-500 to-red-600 text-white hover:scale-105 hover:shadow-red-400/50',
                ]">
                <span v-if="deleting === img.id">Deleting...</span>
                <span v-else>Delete</span>
              </button>
            </div>
          </div>
        </div>
      </transition-group>
    </div>

  <!-- Confirm Delete -->
   <transition name="modal-fade">
      <div
        v-if="showDeleteConfirm"
        class="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4"
        @click.self="showDeleteConfirm = false"
      >
        <div
          class="bg-white p-8 rounded-2xl shadow-2xl text-center max-w-sm w-full transform transition-all"
        >
          <div class="w-16 h-16 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <svg class="w-8 h-8 text-red-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M6 18L18 6M6 6l12 12"
              />
            </svg>
          </div>

          <h2 class="text-2xl font-bold text-gray-800 mb-2">Confirm Delete</h2>
          <p class="text-gray-600 mb-6">Are you sure you want to delete this image? This action cannot be undone.</p>

          <div class="flex gap-3">
            <button
              @click="showDeleteConfirm = false"
              class="flex-1 px-6 py-3 rounded-xl bg-gray-200 text-gray-800 font-semibold hover:bg-gray-300 transition-all duration-300"
            >
              Cancel
            </button>
            <button
              @click="deleteConfirmedImage"
              class="flex-1 px-6 py-3 rounded-xl bg-red-500 text-white font-semibold hover:bg-red-600 transition-all duration-300 transform hover:scale-105"
            >
              Delete
            </button>
          </div>
        </div>
      </div>
    </transition>

  <!-- Print Confirmation Modal -->
  <transition name="modal-fade">
    <div
      v-if="showPrintConfirm"
      class="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4"
      @click.self="showPrintConfirm = false"
    >
      <div class="bg-white p-8 rounded-2xl shadow-2xl text-center max-w-sm w-full transform transition-all">
        <div class="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-4">
          <svg class="w-8 h-8 text-blue-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M17 17h2a2 2 0 002-2v-4a2 2 0 00-2-2H5a2 2 0 00-2 2v4a2 2 0 002 2h2m2 4h6a2 2 0 002-2v-4a2 2 0 00-2-2H9a2 2 0 00-2 2v4a2 2 0 002 2zm8-12V5a2 2 0 00-2-2H9a2 2 0 00-2 2v4h10z" />
          </svg>
        </div>

        <h2 class="text-2xl font-bold text-gray-800 mb-2">Print Results?</h2>
        <p class="text-gray-600 mb-6">
          This will generate a PDF containing your analysis results. Make sure your printer is ready.
        </p>

        <div class="flex gap-3">
          <button
            @click="showPrintConfirm = false"
            class="flex-1 px-6 py-3 rounded-xl bg-gray-200 text-gray-800 font-semibold hover:bg-gray-300 transition-all duration-300"
          >
            Cancel
          </button>
          <button
            @click="printResults"
            class="flex-1 px-6 py-3 rounded-xl bg-blue-500 text-white font-semibold hover:bg-blue-600 transition-all duration-300 transform hover:scale-105"
          >
            Print
          </button>
        </div>
      </div>
    </div>
  </transition>

    <!-- Fullscreen modal -->
    <transition name="scale-fade">
      <div v-if="selectedImage"
        class="fixed inset-0 bg-black/80 backdrop-blur-sm flex items-center justify-center z-50 px-4">
        <div class="relative max-w-5xl w-full h-full flex items-center justify-center">
          <button @click="closeImage"
            class="absolute top-4 right-4 text-white text-3xl font-bold hover:text-red-400 transition">
            ✕
          </button>

          <img :src="selectedImage.url" alt="Zoomed" class="max-h-[90vh] max-w-[95vw] object-contain rounded-2xl
                   border-4 border-blue-200 shadow-2xl" />
        </div>
      </div>
    </transition>
  </div>

  <BottomNav />
</template>

<style scoped>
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

.mobile-menu-enter-active,
.mobile-menu-leave-active {
  transition: all 0.3s ease;
}
.mobile-menu-enter-from,
.mobile-menu-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}
.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.3s ease;
}
.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}
.modal-fade-enter-active > div,
.modal-fade-leave-active > div {
  transition: transform 0.3s ease;
}
.modal-fade-enter-from > div,
.modal-fade-leave-to > div {
  transform: scale(0.9);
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

@keyframes float {

  0%,
  100% {
    transform: translateY(0px) translateX(0px);
  }

  50% {
    transform: translateY(-20px) translateX(10px);
  }
}

@keyframes float-slow {

  0%,
  100% {
    transform: translateY(0px) translateX(0px);
  }

  50% {
    transform: translateY(-30px) translateX(-15px);
  }
}

@keyframes pulse-slow {

  0%,
  100% {
    transform: scale(1);
    opacity: 0.5;
  }

  50% {
    transform: scale(1.1);
    opacity: 0.7;
  }
}

.animate-float {
  animation: float 6s ease-in-out infinite;
}

.animate-float-slow {
  animation: float-slow 10s ease-in-out infinite;
}

.animate-pulse-slow {
  animation: pulse-slow 8s ease-in-out infinite;
}
</style>