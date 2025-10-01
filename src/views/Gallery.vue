<script setup>
import { ref, onMounted } from "vue"
import { supabase } from "@/supabase"

const images = ref([])
const loading = ref(true)
const errorMessage = ref("")
const deleting = ref(null)
const selectedImage = ref(null)

const fetchImages = async () => {
  loading.value = true
  errorMessage.value = ""

  try {
    const { data: { user } } = await supabase.auth.getUser()
    if (!user) {
      errorMessage.value = "You must be logged in to view your gallery."
      loading.value = false
      return
    }

    const { data, error } = await supabase
      .from("images")
      .select("*")
      .eq("user_id", user.id)
      .order("created_at", { ascending: false })

    if (error) throw error

    // Generate signed URLs
    const withUrls = await Promise.all(
      (data || []).map(async (item) => {
        if (item.file_path) {
          const { data: signed } = await supabase
            .storage
            .from("user-images")
            .createSignedUrl(item.file_path, 60 * 60)
          item.url = signed?.signedUrl || null
        }
        return item
      })
    )
    images.value = withUrls
  } catch (err) {
    errorMessage.value = err.message
    console.error("Fetch error:", err.message)
  } finally {
    loading.value = false
  }
}

const deleteImage = async (img) => {
  deleting.value = img.id
  try {
    const { data: { user } } = await supabase.auth.getUser()
    if (!user) return alert("Not logged in.")

    await supabase.storage.from("user-images").remove([img.file_path])
    await supabase.from("images").delete().eq("id", img.id).eq("user_id", user.id)

    images.value = images.value.filter((i) => i.id !== img.id)
  } catch (err) {
    console.error("Delete error:", err.message)
    alert("Failed to delete: " + err.message)
  } finally {
    deleting.value = null
  }
}

const openImage = (img) => {
  selectedImage.value = img
}
const closeImage = () => {
  selectedImage.value = null
}

onMounted(fetchImages)
</script>

<template>
  <div class="p-6 max-w-6xl mx-auto">
    <h1 class="text-3xl font-extrabold text-gray-800 mb-6 flex items-center gap-2">
      <span class="text-yellow-500">📂</span> My Gallery
    </h1>

    <div v-if="loading" class="text-gray-500">Loading...</div>
    <div v-else-if="errorMessage" class="text-red-500">{{ errorMessage }}</div>
    <div v-else-if="images.length === 0" class="text-gray-500">No uploads yet.</div>

    <div v-else class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
      <div
        v-for="img in images"
        :key="img.id"
        class="bg-white rounded-lg shadow-lg overflow-hidden border flex flex-col"
      >
        <!-- Image -->
        <img
          v-if="img.url"
          :src="img.url"
          alt="Uploaded"
          class="w-full h-48 object-cover cursor-pointer border-b border-gray-200"
          @click="openImage(img)"
        />

        <!-- Prediction Info -->
        <div class="p-4 flex-1 flex flex-col justify-between">
          <p class="text-xs text-gray-400">{{ new Date(img.created_at).toLocaleString() }}</p>

          <div v-if="img.prediction" class="mt-3 space-y-3">
            <div v-if="img.prediction.top1" class="border rounded-lg p-2 bg-gray-50">
              <div class="text-sm font-semibold text-gray-700 mb-1">TOP 1</div>
              <div class="text-sm text-gray-700">
                <strong>YOLO:</strong> {{ img.prediction.top1.yolo.label }}
                ({{ (img.prediction.top1.yolo.confidence * 100).toFixed(1) }}%)
              </div>
              <div class="text-sm text-gray-700">
                <strong>EffNet:</strong> {{ img.prediction.top1.effnet.label }}
                ({{ (img.prediction.top1.effnet.confidence * 100).toFixed(1) }}%)
              </div>
              <div class="text-sm text-indigo-700 font-bold">
                <strong>Fused:</strong> {{ img.prediction.top1.fused.label }}
                ({{ (img.prediction.top1.fused.confidence * 100).toFixed(1) }}%)
              </div>
            </div>

            <div v-if="img.prediction.top2" class="border rounded-lg p-2 bg-gray-50">
              <div class="text-sm font-semibold text-gray-700">TOP 2</div>
              {{ img.prediction.top2.label }} ({{ (img.prediction.top2.confidence * 100).toFixed(1) }}%)
            </div>

            <div v-if="img.prediction.top3" class="border rounded-lg p-2 bg-gray-50">
              <div class="text-sm font-semibold text-gray-700">TOP 3</div>
              {{ img.prediction.top3.label }} ({{ (img.prediction.top3.confidence * 100).toFixed(1) }}%)
            </div>
          </div>

          <!-- Delete button (card) -->
          <button
            @click="deleteImage(img)"
            :disabled="deleting === img.id"
            class="mt-3 w-full py-2 rounded-lg font-semibold text-white bg-red-500 hover:bg-red-700 disabled:opacity-50"
          >
            <span v-if="deleting === img.id">Deleting...</span>
            <span v-else>Delete</span>
          </button>
        </div>
      </div>
    </div>

    <!-- Fullscreen Modal with Zoom Animation -->
    <transition name="zoom">
      <div
        v-if="selectedImage"
        class="fixed inset-0 bg-black/90 flex items-center justify-center z-50"
        @click.self="closeImage"
      >
        <div class="relative max-w-5xl w-full h-full flex items-center justify-center">
          <!-- White X only in modal -->
          <button
            @click="closeImage"
            class="absolute top-4 right-4 text-white text-3xl font-bold hover:text-red-400 transition"
          >
            ✕
          </button>
          <img
            :src="selectedImage.url"
            alt="Zoomed"
            class="max-h-[95vh] max-w-[95vw] object-contain rounded-lg border-4 border-white shadow-xl"
          />
        </div>
      </div>
    </transition>
  </div>
</template>

<style scoped>
.zoom-enter-active,
.zoom-leave-active {
  transition: all 0.3s ease;
}
.zoom-enter-from,
.zoom-leave-to {
  transform: scale(0.8);
  opacity: 0;
}
</style>
