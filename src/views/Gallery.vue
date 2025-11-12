<script setup>
import { ref, onMounted, computed } from "vue";
import { supabase } from "@/supabase";
import BottomNav from "../components/Footer.vue";

const images = ref([]);
const loading = ref(true);
const errorMessage = ref("");
const deleting = ref(null);
const selectedImage = ref(null);
const loadedImages = ref({});
const filterMode = ref("all"); // all, recent, older
const sortBy = ref("newest"); // newest, oldest
const showDeleteConfirm = ref(null);

const filteredImages = computed(() => {
  let filtered = [...images.value];
  
  // Sort
  if (sortBy.value === "newest") {
    filtered.sort((a, b) => new Date(b.created_at) - new Date(a.created_at));
  } else {
    filtered.sort((a, b) => new Date(a.created_at) - new Date(b.created_at));
  }
  
  // Filter by time
  if (filterMode.value === "recent") {
    const weekAgo = new Date();
    weekAgo.setDate(weekAgo.getDate() - 7);
    filtered = filtered.filter(img => new Date(img.created_at) > weekAgo);
  } else if (filterMode.value === "older") {
    const weekAgo = new Date();
    weekAgo.setDate(weekAgo.getDate() - 7);
    filtered = filtered.filter(img => new Date(img.created_at) <= weekAgo);
  }
  
  return filtered;
});

const imageCount = computed(() => ({
  all: images.value.length,
  recent: images.value.filter(img => {
    const weekAgo = new Date();
    weekAgo.setDate(weekAgo.getDate() - 7);
    return new Date(img.created_at) > weekAgo;
  }).length,
  older: images.value.filter(img => {
    const weekAgo = new Date();
    weekAgo.setDate(weekAgo.getDate() - 7);
    return new Date(img.created_at) <= weekAgo;
  }).length,
}));

const fetchImages = async () => {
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
  showDeleteConfirm.value = img.id;
};

const cancelDelete = () => {
  showDeleteConfirm.value = null;
};

const deleteImage = async (img) => {
  deleting.value = img.id;
  showDeleteConfirm.value = null;

  try {
    const {
      data: { user },
    } = await supabase.auth.getUser();

    if (!user) return alert("Not logged in.");

    await supabase.storage.from("user-images").remove([img.file_path]);
    await supabase
      .from("images")
      .delete()
      .eq("id", img.id)
      .eq("user_id", user.id);

    images.value = images.value.filter((i) => i.id !== img.id);
  } catch (err) {
    console.error("Delete error:", err.message);
    alert("Failed to delete: " + err.message);
  } finally {
    deleting.value = null;
  }
};

const openImage = (img) => {
  selectedImage.value = img;
  document.body.style.overflow = 'hidden';
};

const closeImage = () => {
  selectedImage.value = null;
  document.body.style.overflow = '';
};

const markImageLoaded = (id) => {
  loadedImages.value[id] = true;
};

const getRelativeTime = (date) => {
  const now = new Date();
  const diff = now - new Date(date);
  const days = Math.floor(diff / (1000 * 60 * 60 * 24));
  
  if (days === 0) return "Today";
  if (days === 1) return "Yesterday";
  if (days < 7) return `${days} days ago`;
  if (days < 30) return `${Math.floor(days / 7)} weeks ago`;
  return new Date(date).toLocaleDateString();
};

onMounted(fetchImages);
</script>

<template>
  <div
    class="relative flex flex-col items-center min-h-screen
           bg-gradient-to-br from-blue-50 via-white to-indigo-50
           dark:from-gray-900 dark:via-gray-800 dark:to-gray-900
           px-4 py-8 transition-colors duration-300"
  >
    <div class="w-full max-w-7xl flex flex-col items-center space-y-6 relative z-10">

      <!-- Header Section -->
      <div class="text-center space-y-3 w-full">
        <div class="flex items-center justify-center gap-3">
          <div class="w-10 h-10 bg-gradient-to-r from-blue-500 to-indigo-600 rounded-xl flex items-center justify-center">
            <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"/>
            </svg>
          </div>
          <h1 class="text-4xl md:text-5xl font-extrabold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
            My Gallery
          </h1>
        </div>
        <p class="text-gray-600 dark:text-gray-300">Review your past scans and AI predictions</p>
        
        <!-- Stats Bar -->
        <div v-if="!loading && images.length > 0" class="flex justify-center gap-4 pt-2">
          <div class="px-4 py-2 bg-white dark:bg-gray-800 rounded-xl shadow-md border border-gray-200 dark:border-gray-700">
            <div class="text-2xl font-bold text-blue-600">{{ images.length }}</div>
            <div class="text-xs text-gray-500 dark:text-gray-400">Total Scans</div>
          </div>
          <div class="px-4 py-2 bg-white dark:bg-gray-800 rounded-xl shadow-md border border-gray-200 dark:border-gray-700">
            <div class="text-2xl font-bold text-green-600">{{ imageCount.recent }}</div>
            <div class="text-xs text-gray-500 dark:text-gray-400">This Week</div>
          </div>
        </div>
      </div>

      <!-- Filter & Sort Controls -->
      <div 
        v-if="!loading && images.length > 0" 
        class="w-full flex flex-col sm:flex-row gap-3 justify-between items-center bg-white dark:bg-gray-800 p-4 rounded-2xl shadow-lg border border-gray-200 dark:border-gray-700"
      >
        <!-- Filter Tabs -->
        <div class="flex gap-2">
          <button
            v-for="mode in ['all', 'recent', 'older']"
            :key="mode"
            @click="filterMode = mode"
            class="px-4 py-2 rounded-xl font-semibold text-sm transition-all duration-300"
            :class="filterMode === mode 
              ? 'bg-gradient-to-r from-blue-500 to-indigo-600 text-white shadow-md' 
              : 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600'"
          >
            {{ mode === 'all' ? 'All' : mode === 'recent' ? 'Recent' : 'Older' }}
            <span class="ml-1 text-xs opacity-80">
              ({{ mode === 'all' ? imageCount.all : mode === 'recent' ? imageCount.recent : imageCount.older }})
            </span>
          </button>
        </div>
        
        <!-- Sort Dropdown -->
        <div class="flex items-center gap-2">
          <span class="text-sm text-gray-600 dark:text-gray-400 font-medium">Sort:</span>
          <select
            v-model="sortBy"
            class="px-3 py-2 bg-gray-100 dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded-xl text-sm font-medium text-gray-700 dark:text-gray-300 focus:outline-none focus:ring-2 focus:ring-blue-500 cursor-pointer"
          >
            <option value="newest">Newest First</option>
            <option value="oldest">Oldest First</option>
          </select>
        </div>
      </div>

      <!-- Loading State -->
      <div v-if="loading" class="flex flex-col items-center space-y-4 py-20">
        <div class="loader-dots"></div>
        <p class="text-gray-600 dark:text-gray-300 font-medium animate-pulse">Loading your gallery...</p>
      </div>

      <!-- Error State -->
      <div v-else-if="errorMessage" class="w-full max-w-md">
        <div class="bg-red-50 dark:bg-red-900/20 border-2 border-red-200 dark:border-red-800 rounded-2xl p-6 text-center">
          <div class="w-12 h-12 bg-red-100 dark:bg-red-900/50 rounded-full flex items-center justify-center mx-auto mb-3">
            <svg class="w-6 h-6 text-red-600 dark:text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/>
            </svg>
          </div>
          <p class="text-red-600 dark:text-red-400 font-semibold">{{ errorMessage }}</p>
        </div>
      </div>

      <!-- Empty State -->
      <div
        v-else-if="filteredImages.length === 0 && images.length === 0"
        class="flex flex-col items-center justify-center py-20 px-6 text-center
               bg-white/90 dark:bg-gray-800/90 rounded-3xl shadow-2xl border-2
               border-gray-200 dark:border-gray-700 max-w-lg mx-auto"
      >
        <div class="w-24 h-24 bg-gradient-to-br from-blue-100 to-indigo-100 dark:from-blue-900/30 dark:to-indigo-900/30 rounded-full flex items-center justify-center mb-6 animate-bounce">
          <svg class="w-12 h-12 text-blue-600 dark:text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"/>
          </svg>
        </div>
        <h2 class="text-2xl font-bold text-gray-800 dark:text-gray-200 mb-3">No Scans Yet</h2>
        <p class="text-gray-600 dark:text-gray-400 mb-6 max-w-sm">
          Your past scans and AI predictions will appear here. Start by uploading your first skin scan!
        </p>
        <router-link
          to="/guide"
          class="bg-gradient-to-r from-blue-500 to-indigo-600 text-white px-8 py-3 rounded-xl
                 font-semibold shadow-lg hover:scale-105 hover:shadow-xl transition-all duration-300 flex items-center gap-2"
        >
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
          </svg>
          Upload Your First Scan
        </router-link>
      </div>

      <!-- No Results in Filter -->
      <div
        v-else-if="filteredImages.length === 0 && images.length > 0"
        class="flex flex-col items-center justify-center py-16 px-6 text-center"
      >
        <div class="text-6xl mb-4">🔍</div>
        <h3 class="text-xl font-bold text-gray-700 dark:text-gray-200 mb-2">No Results</h3>
        <p class="text-gray-600 dark:text-gray-400">No images found in this filter. Try a different one!</p>
      </div>

      <!-- Image Grid -->
      <transition-group
        name="fade-slide"
        tag="div"
        class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6 w-full"
      >
        <div
          v-for="img in filteredImages"
          :key="img.id"
          class="group bg-white dark:bg-gray-800 border-2 border-gray-200 dark:border-gray-700
                 rounded-2xl shadow-lg flex flex-col overflow-hidden
                 hover:shadow-2xl hover:scale-[1.02] hover:border-blue-300 dark:hover:border-blue-600
                 transition-all duration-300"
        >
          <!-- Image Container -->
          <div class="relative w-full h-56 bg-gradient-to-br from-gray-100 to-gray-200 dark:from-gray-700 dark:to-gray-800 overflow-hidden">
            <!-- Loading Placeholder -->
            <div
              v-if="!loadedImages[img.id]"
              class="absolute inset-0 flex items-center justify-center"
            >
              <div class="loader-dots"></div>
            </div>
            
            <!-- Image -->
            <img
              v-if="img.url"
              :src="img.url"
              alt="Uploaded scan"
              class="w-full h-full object-cover cursor-pointer transition-all duration-500 group-hover:scale-110"
              :class="{
                'opacity-0': !loadedImages[img.id],
                'opacity-100': loadedImages[img.id],
              }"
              @load="markImageLoaded(img.id)"
              @click="openImage(img)"
            />
            
            <!-- Zoom Icon Overlay -->
            <div class="absolute inset-0 bg-black/0 group-hover:bg-black/30 transition-all duration-300 flex items-center justify-center opacity-0 group-hover:opacity-100">
              <div class="bg-white/90 p-3 rounded-full">
                <svg class="w-6 h-6 text-gray-800" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0zM10 7v6m3-3H7"/>
                </svg>
              </div>
            </div>

            <!-- Date Badge -->
            <div class="absolute top-3 right-3 bg-black/70 backdrop-blur-sm text-white px-3 py-1 rounded-full text-xs font-semibold">
              {{ getRelativeTime(img.created_at) }}
            </div>
          </div>

          <!-- Content -->
          <div class="p-5 flex-1 flex flex-col space-y-3">
            <!-- Timestamp -->
            <p class="text-xs text-gray-500 dark:text-gray-400 flex items-center gap-1">
              <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/>
              </svg>
              {{ new Date(img.created_at).toLocaleString() }}
            </p>

            <!-- Predictions -->
            <div v-if="img.prediction" class="space-y-2">
              <!-- TOP 1 -->
              <div
                v-if="img.prediction.top1"
                class="border-2 border-blue-400 dark:border-blue-500 rounded-xl p-3
                       bg-gradient-to-br from-blue-50 to-indigo-50
                       dark:from-blue-900/20 dark:to-indigo-900/20 shadow-md"
              >
                <div class="flex items-center justify-between mb-2">
                  <span class="text-xs font-bold text-blue-700 dark:text-blue-300">🥇 TOP PREDICTION</span>
                  <span class="text-xs font-bold text-blue-600 dark:text-blue-400">
                    {{ (img.prediction.top1.fused.confidence*100).toFixed(1) }}%
                  </span>
                </div>
                <div class="text-sm font-bold text-gray-800 dark:text-gray-200 mb-2">
                  {{ img.prediction.top1.fused.label }}
                </div>
                <div class="space-y-1 text-xs text-gray-600 dark:text-gray-400">
                  <div class="flex justify-between">
                    <span>YOLO:</span>
                    <span class="font-semibold">{{ img.prediction.top1.yolo.label }} ({{ (img.prediction.top1.yolo.confidence*100).toFixed(1) }}%)</span>
                  </div>
                  <div class="flex justify-between">
                    <span>EffNet:</span>
                    <span class="font-semibold">{{ img.prediction.top1.effnet.label }} ({{ (img.prediction.top1.effnet.confidence*100).toFixed(1) }}%)</span>
                  </div>
                </div>
              </div>

              <!-- TOP 2 & 3 -->
              <div class="grid grid-cols-2 gap-2">
                <div
                  v-if="img.prediction.top2"
                  class="border border-gray-300 dark:border-gray-600 rounded-lg p-2
                         bg-gray-50 dark:bg-gray-700/50"
                >
                  <div class="text-[10px] font-semibold text-gray-600 dark:text-gray-300 mb-1">🥈 TOP 2</div>
                  <p class="text-xs font-medium text-gray-800 dark:text-gray-200">
                    {{ img.prediction.top2.label }}
                  </p>
                  <p class="text-[10px] text-gray-500 dark:text-gray-400">
                    {{ (img.prediction.top2.confidence*100).toFixed(1) }}%
                  </p>
                </div>

                <div
                  v-if="img.prediction.top3"
                  class="border border-gray-300 dark:border-gray-600 rounded-lg p-2
                         bg-gray-50 dark:bg-gray-700/50"
                >
                  <div class="text-[10px] font-semibold text-gray-600 dark:text-gray-300 mb-1">🥉 TOP 3</div>
                  <p class="text-xs font-medium text-gray-800 dark:text-gray-200">
                    {{ img.prediction.top3.label }}
                  </p>
                  <p class="text-[10px] text-gray-500 dark:text-gray-400">
                    {{ (img.prediction.top3.confidence*100).toFixed(1) }}%
                  </p>
                </div>
              </div>
            </div>

            <!-- Disclaimer -->
            <div class="bg-amber-50 dark:bg-amber-900/20 border border-amber-200 dark:border-amber-800 rounded-lg px-3 py-2 text-[10px]">
              <span class="font-bold text-amber-700 dark:text-amber-400">⚠️ DISCLAIMER:</span>
              <span class="text-gray-700 dark:text-gray-300">
                Not a substitute for professional medical advice.
              </span>
            </div>

            <!-- Delete Button -->
            <div class="pt-2">
              <button
                v-if="showDeleteConfirm !== img.id"
                @click="confirmDelete(img)"
                class="w-full py-2.5 rounded-xl text-sm font-semibold 
                       bg-gradient-to-r from-red-500 to-red-600 text-white
                       hover:from-red-600 hover:to-red-700
                       shadow-md hover:shadow-lg hover:scale-105
                       transition-all duration-300 flex items-center justify-center gap-2"
              >
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/>
                </svg>
                Delete Scan
              </button>
              
              <!-- Confirm Delete -->
              <div v-else class="flex gap-2">
                <button
                  @click="deleteImage(img)"
                  :disabled="deleting === img.id"
                  class="flex-1 py-2.5 rounded-xl text-sm font-semibold 
                         bg-red-600 text-white hover:bg-red-700
                         disabled:opacity-50 disabled:cursor-not-allowed
                         transition-all duration-300"
                >
                  {{ deleting === img.id ? 'Deleting...' : 'Confirm' }}
                </button>
                <button
                  @click="cancelDelete"
                  :disabled="deleting === img.id"
                  class="flex-1 py-2.5 rounded-xl text-sm font-semibold 
                         bg-gray-300 dark:bg-gray-600 text-gray-800 dark:text-gray-200
                         hover:bg-gray-400 dark:hover:bg-gray-500
                         disabled:opacity-50 disabled:cursor-not-allowed
                         transition-all duration-300"
                >
                  Cancel
                </button>
              </div>
            </div>
          </div>
        </div>
      </transition-group>
    </div>

    <!-- Fullscreen Modal -->
    <transition name="modal-fade">
      <div
        v-if="selectedImage"
        class="fixed inset-0 bg-black/90 backdrop-blur-md flex items-center justify-center z-50 p-4"
        @click.self="closeImage"
      >
        <div class="relative max-w-7xl w-full h-full flex flex-col items-center justify-center">
          <!-- Close Button -->
          <button
            @click="closeImage"
            class="absolute top-4 right-4 w-12 h-12 bg-white/10 hover:bg-white/20 backdrop-blur-sm 
                   text-white rounded-full flex items-center justify-center
                   transition-all duration-300 hover:scale-110 z-10"
          >
            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
            </svg>
          </button>

          <!-- Image Info -->
          <div class="absolute top-4 left-4 bg-black/70 backdrop-blur-sm text-white px-4 py-2 rounded-xl">
            <p class="text-sm font-semibold">{{ getRelativeTime(selectedImage.created_at) }}</p>
            <p class="text-xs opacity-80">{{ new Date(selectedImage.created_at).toLocaleString() }}</p>
          </div>

          <!-- Image -->
          <img
            :src="selectedImage.url"
            alt="Full size scan"
            class="max-h-[85vh] max-w-[95vw] object-contain rounded-2xl
                   shadow-2xl border-4 border-white/20"
          />
        </div>
      </div>
    </transition>
  </div>

  <BottomNav />
</template>

<style scoped>
.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: all 0.3s ease;
}
.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}

.fade-slide-enter-active {
  transition: all 0.5s ease;
}
.fade-slide-leave-active {
  transition: all 0.3s ease;
  position: absolute;
}
.fade-slide-enter-from {
  opacity: 0;
  transform: translateY(30px) scale(0.95);
}
.fade-slide-leave-to {
  opacity: 0;
  transform: scale(0.95);
}

.loader-dots {
  display: flex;
  gap: 8px;
}
.loader-dots::before,
.loader-dots::after {
  content: "";
  width: 12px;
  height: 12px;
  background: linear-gradient(135deg, #3b82f6, #6366f1);
  border-radius: 50%;
  animation: bounce 0.6s infinite alternate;
}
.loader-dots::after {
  animation-delay: 0.2s;
}

@keyframes bounce {
  from {
    transform: translateY(0);
    opacity: 0.8;
  }
  to {
    transform: translateY(-15px);
    opacity: 1;
  }
}
</style>