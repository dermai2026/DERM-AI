<script setup>
import { ref, onMounted, onUnmounted, computed } from "vue"
import { useRoute, useRouter } from "vue-router"
import { supabase } from "@/supabase"
import { useDarkMode } from '@/composables/useDarkMode';

const { isDarkMode, toggleDarkMode } = useDarkMode();

const isOpen = ref(false);
const newNav = ref(false);
const route = useRoute();
const router = useRouter();
const user = ref(null);
const showLogoutModal = ref(false);

const toggleMenu = () => {
  isOpen.value = !isOpen.value;
};

const toggleRegAndLog = () => {
  newNav.value = !newNav.value;
  isOpen.value = false;
};

const navLinks = [
  { name: "Home", href: "/home" },
  { name: "Guide", href: "/guide" },
  { name: "About Us", href: "/about" },
  { name: "Gallery", href: "/gallery" },
];

const showAuthLinks = computed(() => {
  return !user.value && !(route.path === "/login" || route.path === "/register");
});

const logout = async () => {
  await supabase.auth.signOut();
  user.value = null;
  showLogoutModal.value = false;
  router.push("/login");
};

const handleResize = () => {
  if (window.innerWidth >= 640) {
    isOpen.value = false;
  }
};

onMounted(() => {
  window.addEventListener("resize", handleResize);
  handleResize();

  supabase.auth.onAuthStateChange((event, session) => {
    user.value = session?.user || null;
  });

  supabase.auth.getUser().then(({ data }) => {
    user.value = data.user;
  });
});

onUnmounted(() => {
  window.removeEventListener("resize", handleResize);
});
</script>

<template>
  <!-- ✅ GLOBAL DARK MODE BUTTON (Always Visible) -->
  <button
    @click="toggleDarkMode"
    class="fixed top-4 right-4 z-[200000] w-10 h-10 rounded-full bg-gray-200 dark:bg-gray-700 flex items-center justify-center shadow-lg hover:scale-110 transition-all duration-300"
  >
    <svg v-if="!isDarkMode" class="h-5 w-5 text-yellow-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
        d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z" />
    </svg>

    <svg v-else class="h-5 w-5 text-blue-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
        d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z" />
    </svg>
  </button>

  <!-- ✅ DESKTOP NAVBAR -->
  <div
    class="bg-[#00296B] sticky top-0 px-5 flex items-center max-sm:hidden z-40"
    v-if="!newNav"
  >
    <img src="../assets/Logo_4png-removebg-preview.png" alt="DermAI" class="logo"/>

    <div class="flex items-center space-x-8 ml-auto text-base p-3 sm:space-x-5 sm:text-sm">
      <RouterLink 
        v-for="navLink in navLinks" 
        :key="navLink.name" 
        :to="navLink.href"
        class="text-white hover:text-gray-300 transition"
      >
        {{ navLink.name }}
      </RouterLink>

      <template v-if="showAuthLinks">
        <RouterLink to="/login" class="text-white hover:text-gray-300">Login</RouterLink>
        <RouterLink to="/register" class="text-white hover:text-gray-300">Register</RouterLink>
      </template>

      <template v-else-if="user">
        <button @click="showLogoutModal = true" class="text-white hover:text-gray-300">Logout</button>
      </template>
    </div>
  </div>

  <!-- ✅ MOBILE NAVBAR -->
  <div :class="newNav ? 'hidden' : 'flex flex-col sm:hidden'">
    <div class="fixed top-0 left-0 w-full bg-[#00296B] z-40 flex justify-between items-center px-5 h-20">
      <img src="../assets/Logo_4png-removebg-preview.png" alt="DermAI" class="h-20" />

      <button @click="toggleMenu" class="text-white text-3xl focus:outline-none">
        ☰
      </button>
    </div>

    <!-- ✅ Mobile menu overlay -->
    <div
      class="fixed top-0 left-0 w-full h-full bg-[#00296b] text-white transform transition-transform duration-300 z-[9999] flex flex-col justify-between"
      :class="{ 'translate-y-0': isOpen, '-translate-y-full': !isOpen }"
    >
      <nav class="flex flex-col space-y-7 p-4 items-center py-6">
        <div class="flex text-3xl space-x-2 font-bold font-sans">
          <p class="text-[#0064ef]">Scan your</p>
          <p>skin</p>
          <p class="text-[#0067F6]">now!</p>
        </div>

        <RouterLink
          v-for="navLink in navLinks"
          :key="navLink.name"
          :to="navLink.href"
          class="text-lg font-semibold border-2 border-white rounded-full px-4 py-1.5 text-center hover:bg-white hover:text-black transition-colors w-35"
          @click="toggleMenu"
        >
          {{ navLink.name }}
        </RouterLink>

        <template v-if="showAuthLinks">
          <RouterLink
            @click="toggleRegAndLog"
            to="/register"
            class="text-lg font-semibold border-2 border-white rounded-full px-4 py-1.5 text-center hover:bg-white hover:text-black"
          >
            Register
          </RouterLink>

          <RouterLink
            @click="toggleRegAndLog"
            to="/login"
            class="text-lg font-semibold border-2 border-white rounded-full px-4 py-1.5 text-center hover:bg-white hover:text-black"
          >
            Login
          </RouterLink>
        </template>

        <template v-else-if="user">
          <button
            @click="showLogoutModal = true"
            class="text-lg font-semibold border-2 border-white rounded-full px-4 py-1.5 hover:bg-white hover:text-black"
          >
            Logout
          </button>
        </template>
      </nav>

      <button
        v-if="isOpen"
        @click="toggleMenu"
        class="mt-5 bg-[#0E67F6]/30 h-15 flex items-center justify-center"
      >
        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5"
             stroke="currentColor" class="w-7 h-7 text-white">
          <path stroke-linecap="round" stroke-linejoin="round" d="m4.5 18.75 7.5-7.5 7.5 7.5" />
          <path stroke-linecap="round" stroke-linejoin="round" d="m4.5 12.75 7.5-7.5 7.5 7.5" />
        </svg>
      </button>
    </div>
  </div>

  <!-- ✅ Logout Modal -->
  <div
    v-if="showLogoutModal"
    class="fixed inset-0 bg-black/50 flex items-center justify-center z-[150000]"
  >
    <div class="bg-white p-6 rounded-lg shadow-xl text-center max-w-sm w-full">
      <h2 class="text-lg font-semibold text-gray-800 mb-4">Confirm Logout</h2>
      <p class="text-gray-600 mb-6">Are you sure you want to log out?</p>

      <div class="flex justify-center gap-4">
        <button
          @click="logout"
          class="px-4 py-2 rounded-md bg-red-500 text-white font-semibold hover:bg-red-600 transition"
        >
          Logout
        </button>

        <button
          @click="showLogoutModal = false"
          class="px-4 py-2 rounded-md bg-gray-300 text-gray-800 font-semibold hover:bg-gray-400 transition"
        >
          Cancel
        </button>
      </div>
    </div>
  </div>

  <!-- ✅ Navbar for Login/Register (back button) -->
  <div
    class="bg-[#00296B] sticky px-5 items-center opacity-90 z-40"
    :class="newNav ? 'flex' : 'hidden'"
  >
    <img src="../assets/Logo_4png-removebg-preview.png" alt="DermAI" class="logo"/>

    <RouterLink
      to="/"
      class="ml-auto text-white hover:text-gray-400 transition-colors"
      @click="toggleRegAndLog"
    >
      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5"
           stroke="currentColor" class="w-6 h-6">
        <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 19.5 8.25 12l7.5-7.5" />
      </svg>
    </RouterLink>
  </div>
</template>
