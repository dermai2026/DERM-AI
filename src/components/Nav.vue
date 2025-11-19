<script setup>
import { ref, onMounted, onUnmounted, computed } from "vue"
import { useRoute, useRouter } from "vue-router"
import { supabase } from "@/supabase"

const isOpen = ref(false)
const newNav = ref(false)
const route = useRoute()
const router = useRouter()
const user = ref(null)
const showLogoutModal = ref(false)

// Toggle mobile menu
const toggleMenu = () => {
  isOpen.value = !isOpen.value
  document.body.style.overflow = isOpen.value ? "hidden" : ""
}

// Toggle between login/register nav
const toggleRegAndLog = () => {
  newNav.value = !newNav.value
  isOpen.value = false
  document.body.style.overflow = ""
}

const navLinks = [
  { name: "Home", href: "/home" },
  { name: "Scan", href: "/scan" },
  { name: "Guide", href: "/guide" },
  { name: "About Us", href: "/about" },
  { name: "Gallery", href: "/gallery" },
]

// Show login/register links only when logged out
const showAuthLinks = computed(() => {
  return !user.value && !(route.path === "/login" || route.path === "/register")
})

// Active route styling
const isActiveRoute = (href) => route.path === href

// Logout
const logout = async () => {
  await supabase.auth.signOut()
  user.value = null
  showLogoutModal.value = false
  router.push("/login")
}

// Handle resize (close mobile menu when large screen)
const handleResize = () => {
  if (window.innerWidth >= 640) {
    isOpen.value = false
    document.body.style.overflow = ""
  }
}

// Safely get display name and initials
const displayInitial = computed(() => {
  const name = user.value?.user_metadata?.name
  const email = user.value?.email
  return name?.charAt(0)?.toUpperCase?.() || email?.charAt(0)?.toUpperCase?.() || ""
})

const displayName = computed(() => {
  const name = user.value?.user_metadata?.name
  const email = user.value?.email
  return name || (email ? email.split("@")[0] : "")
})

// Initialize user listener
onMounted(() => {
  window.addEventListener("resize", handleResize)
  handleResize()

  // Track auth state changes
  supabase.auth.onAuthStateChange((event, session) => {
    user.value = session?.user || null
  })

  // Load current user on mount
  supabase.auth.getUser().then(({ data }) => {
    user.value = data.user
  })
})

onUnmounted(() => {
  window.removeEventListener("resize", handleResize)
  document.body.style.overflow = ""
})
</script>

<template>
  <!-- DESKTOP NAVBAR -->
  <nav
    class="bg-[#00296B] sticky top-0 px-6 lg:px-8 flex items-center max-sm:hidden z-50 shadow-lg h-20"
    v-if="!newNav"
  >
    <!-- Logo -->
    <RouterLink to="/home" class="flex items-center">
      <img
        src="../assets/Logo_4png-removebg-preview.png"
        alt="DermAI"
        class="h-16 w-auto hover:scale-105 transition-transform duration-300"
      />
    </RouterLink>

    <!-- Navigation Links -->
    <div class="flex items-center space-x-1 lg:space-x-2 ml-auto">
      <RouterLink
        v-for="navLink in navLinks"
        :key="navLink.name"
        :to="navLink.href"
        class="relative px-4 py-2 text-white font-medium transition-all duration-300 rounded-lg hover:bg-white/10 group"
        :class="{ 'bg-white/20': isActiveRoute(navLink.href) }"
      >
        {{ navLink.name }}
        <span
          class="absolute bottom-0 left-0 w-full h-0.5 bg-blue-400 transform scale-x-0 group-hover:scale-x-100 transition-transform duration-300"
          :class="{ 'scale-x-100': isActiveRoute(navLink.href) }"
        ></span>
      </RouterLink>

      <!-- Auth Links -->
      <template v-if="showAuthLinks">
        <RouterLink
          to="/login"
          class="px-4 py-2 text-white font-medium transition-all duration-300 rounded-lg hover:bg-white/10"
        >
          Login
        </RouterLink>
        <RouterLink
          to="/register"
          class="px-5 py-2 bg-blue-500 text-white font-semibold rounded-lg hover:bg-blue-600 transition-all duration-300 transform hover:scale-105 shadow-md"
        >
          Register
        </RouterLink>
      </template>

      <!-- Logged-in User -->
      <template v-else-if="user">
        <div class="flex items-center gap-3 pl-2">
          <div class="flex items-center gap-2 px-3 py-1.5 bg-white/10 rounded-lg">
            <div class="w-8 h-8 bg-blue-400 rounded-full flex items-center justify-center">
              <span class="text-white font-bold text-sm">{{ displayInitial }}</span>
            </div>
            <span class="text-white text-sm font-medium hidden lg:block">
              {{ displayName }}
            </span>
          </div>
          <button
            @click="showLogoutModal = true"
            class="px-4 py-2 bg-red-500 text-white font-semibold rounded-lg hover:bg-red-600 transition-all duration-300 transform hover:scale-105"
          >
            Logout
          </button>
        </div>
      </template>
    </div>
  </nav>

  <!-- MOBILE NAVBAR -->
  <div :class="newNav ? 'hidden' : 'flex flex-col sm:hidden'">
    <!-- Mobile Header -->
    <div
      class="fixed top-0 left-0 w-full bg-[#00296B] z-50 flex justify-between items-center px-5 h-20 shadow-lg"
    >
      <RouterLink to="/home">
        <img src="../assets/Logo_4png-removebg-preview.png" alt="DermAI" class="h-16 w-auto" />
      </RouterLink>

      <button
        @click="toggleMenu"
        class="text-white focus:outline-none transition-transform duration-300 hover:scale-110"
        :class="{ 'rotate-90': isOpen }"
      >
        <svg
          v-if="!isOpen"
          xmlns="http://www.w3.org/2000/svg"
          fill="none"
          viewBox="0 0 24 24"
          stroke-width="2"
          stroke="currentColor"
          class="w-8 h-8"
        >
          <path stroke-linecap="round" stroke-linejoin="round" d="M3.75 6.75h16.5M3.75 12h16.5m-16.5 5.25h16.5" />
        </svg>
        <svg
          v-else
          xmlns="http://www.w3.org/2000/svg"
          fill="none"
          viewBox="0 0 24 24"
          stroke-width="2"
          stroke="currentColor"
          class="w-8 h-8"
        >
          <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12" />
        </svg>
      </button>
    </div>

    <!-- Mobile Menu -->
    <transition name="mobile-menu">
      <div
        v-if="isOpen"
        class="fixed top-20 left-0 w-full h-[calc(100vh-5rem)] bg-[#00296b] text-white z-40 flex flex-col overflow-y-auto"
      >
        <nav class="flex flex-col space-y-4 p-6 pt-8">
          <!-- Tagline -->
          <div class="flex flex-col text-center space-y-2 mb-4 pb-6 border-b border-white/20">
            <div class="flex justify-center items-center space-x-2 text-2xl font-bold">
              <p class="text-blue-400">Scan your</p>
              <p>skin</p>
            </div>
            <p class="text-blue-400 text-2xl font-bold">now!</p>
          </div>

          <!-- User Info -->
          <div v-if="user" class="flex items-center gap-3 p-4 bg-white/10 rounded-xl mb-2">
            <div class="w-12 h-12 bg-blue-400 rounded-full flex items-center justify-center flex-shrink-0">
              <span class="text-white font-bold text-lg">{{ displayInitial }}</span>
            </div>
            <div class="flex flex-col overflow-hidden">
              <span class="text-white text-sm font-semibold truncate">{{ displayName }}</span>
              <span class="text-blue-300 text-xs truncate">{{ user.email }}</span>
            </div>
          </div>

          <!-- Navigation Links -->
          <RouterLink
            v-for="navLink in navLinks"
            :key="navLink.name"
            :to="navLink.href"
            class="text-lg font-semibold border-2 border-white rounded-xl px-6 py-3 text-center transition-all duration-300 transform hover:scale-105"
            :class="isActiveRoute(navLink.href)
              ? 'bg-white text-[#00296B] border-white'
              : 'hover:bg-white hover:text-[#00296B]'"
            @click="toggleMenu"
          >
            {{ navLink.name }}
          </RouterLink>

          <!-- Auth Links -->
          <template v-if="showAuthLinks">
            <div class="pt-4 border-t border-white/20 space-y-4">
              <RouterLink
                @click="toggleRegAndLog"
                to="/register"
                class="block text-lg font-semibold bg-blue-500 rounded-xl px-6 py-3 text-center hover:bg-blue-600 transition-all duration-300 transform hover:scale-105"
              >
                Register Now
              </RouterLink>

              <RouterLink
                @click="toggleRegAndLog"
                to="/login"
                class="block text-lg font-semibold border-2 border-white rounded-xl px-6 py-3 text-center hover:bg-white hover:text-[#00296B] transition-all duration-300 transform hover:scale-105"
              >
                Login
              </RouterLink>
            </div>
          </template>

          <template v-else-if="user">
            <button
              @click="showLogoutModal = true; toggleMenu()"
              class="text-lg font-semibold bg-red-500 rounded-xl px-6 py-3 text-center hover:bg-red-600 transition-all duration-300 transform hover:scale-105 mt-4"
            >
              Logout
            </button>
          </template>
        </nav>

        <!-- Close Button -->
        <div class="mt-auto sticky bottom-0 bg-[#00296B]">
          <button
            @click="toggleMenu"
            class="w-full bg-blue-500/30 hover:bg-blue-500/50 h-16 flex items-center justify-center transition-colors"
          >
            <svg
              xmlns="http://www.w3.org/2000/svg"
              fill="none"
              viewBox="0 0 24 24"
              stroke-width="2"
              stroke="currentColor"
              class="w-8 h-8 text-white animate-bounce"
            >
              <path stroke-linecap="round" stroke-linejoin="round" d="m4.5 18.75 7.5-7.5 7.5 7.5" />
              <path stroke-linecap="round" stroke-linejoin="round" d="m4.5 12.75 7.5-7.5 7.5 7.5" />
            </svg>
          </button>
        </div>
      </div>
    </transition>
  </div>

  <!-- Logout Modal -->
  <transition name="modal-fade">
    <div
      v-if="showLogoutModal"
      class="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4"
      @click.self="showLogoutModal = false"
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
              d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1"
            />
          </svg>
        </div>

        <h2 class="text-2xl font-bold text-gray-800 mb-2">Confirm Logout</h2>
        <p class="text-gray-600 mb-6">Are you sure you want to log out of your account?</p>

        <div class="flex gap-3">
          <button
            @click="showLogoutModal = false"
            class="flex-1 px-6 py-3 rounded-xl bg-gray-200 text-gray-800 font-semibold hover:bg-gray-300 transition-all duration-300"
          >
            Cancel
          </button>
          <button
            @click="logout"
            class="flex-1 px-6 py-3 rounded-xl bg-red-500 text-white font-semibold hover:bg-red-600 transition-all duration-300 transform hover:scale-105"
          >
            Logout
          </button>
        </div>
      </div>
    </div>
  </transition>

  <!-- Navbar for Login/Register -->
  <nav
    class="bg-[#00296B] sticky top-0 px-5 items-center shadow-lg z-50 h-20"
    :class="newNav ? 'flex' : 'hidden'"
  >
    <RouterLink to="/home" class="flex items-center">
      <img
        src="../assets/Logo_4png-removebg-preview.png"
        alt="DermAI"
        class="h-16 w-auto hover:scale-105 transition-transform duration-300"
      />
    </RouterLink>

    <RouterLink
      to="/home"
      class="ml-auto text-white hover:text-blue-300 transition-all duration-300 transform hover:scale-110 p-2 rounded-lg hover:bg-white/10"
      @click="toggleRegAndLog"
    >
      <svg
        xmlns="http://www.w3.org/2000/svg"
        fill="none"
        viewBox="0 0 24 24"
        stroke-width="2"
        stroke="currentColor"
        class="w-7 h-7"
      >
        <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 19.5 8.25 12l7.5-7.5" />
      </svg>
    </RouterLink>
  </nav>
</template>

<style scoped>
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
</style>
