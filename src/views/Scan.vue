<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import PrivacyNotice from "@/components/PrivacyNotice.vue";

const accepted = ref(false);
const router = useRouter();

const handleAccept = () => {
  accepted.value = true;
};

const handleDecline = () => {
  // force them away if they decline
  router.push("/");
};
</script>

<template>
  <div class="p-6 min-h-[60vh] flex items-start justify-center">
    <!-- Privacy Notice Modal (blocks content until accepted) -->
    <PrivacyNotice
      :show="!accepted"
      @accepted="handleAccept"
      @declined="handleDecline"
    />

    <!-- Page content only visible after acceptance -->
    <div v-if="accepted" class="max-w-3xl w-full text-black">
      <h1 class="text-2xl font-bold mb-4">Scan Page</h1>
      <p class="text-gray-700 mb-6">Scanning functionality appears here once the privacy notice is accepted.</p>

      <!-- Put your scanning UI here -->
    </div>
  </div>
</template>
