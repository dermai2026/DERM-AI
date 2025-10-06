<script setup>
import { ref, onMounted, onUnmounted, computed } from "vue"
import { useRoute, useRouter } from "vue-router"
import { supabase } from "@/supabase"

const isOpen = ref(false)
const newNav = ref(false)
const route = useRoute()
const router = useRouter()
const user = ref(null)
const showLogoutModal = ref(false) // ✅ modal state

const toggleMenu = () => {
  isOpen.value = !isOpen.value
}
const toggleRegAndLog = () => {
  newNav.value = !newNav.value
  isOpen.value = false
}

const navLinks = [
  { name: "Home", href: "/home" },
  { name: "Guide", href: "/guide" },
  { name: "About Us", href: "/about" },
  { name: "Gallery", href: "/gallery" },
]

// ✅ Hide login/register if user is logged in OR on login/register route
const showAuthLinks = computed(() => {
  return !user.value && !(route.path === "/login" || route.path === "/register")
})

const logout = async () => {
  await supabase.auth.signOut()
  user.value = null
  showLogoutModal.value = false
  router.push("/login")
}

const handleResize = () => {
  if (window.innerWidth >= 640) {
    isOpen.value = false
  }
}

onMounted(() => {
  window.addEventListener("resize", handleResize)
  handleResize()

  supabase.auth.onAuthStateChange((event, session) => {
    user.value = session?.user || null
  })

  supabase.auth.getUser().then(({ data }) => {
    user.value = data.user
  })
})

onUnmounted(() => {
  window.removeEventListener("resize", handleResize)
})
</script>

<template>
  <!-- For md to 2xl screen -->
  <div
<<<<<<< HEAD
    class="bg-[#00296B] sticky top-0 px-5 flex items-center max-sm:hidden opacity-90 z-50"
  v-if="!newNav"
=======
    class="bg-[#0B2D6B] sticky px-5 flex items-center max-sm:hidden opacity-90"
    v-if="!newNav"
>>>>>>> origin/LATO
  >
    <img src="../assets/Logo_4png-removebg-preview.png" alt="DermAI" class="logo" />

    <!-- ✅ Container for nav links and logout -->
    <div class="flex items-center space-x-8 ml-auto text-base p-3 sm:space-x-5 sm:text-sm">
      <RouterLink
        v-for="link in navLinks"
        :key="link.name"
        :to="link.href"
        class="flex items-center px-3 py-1 text-white hover:text-gray-400 underline-offset-4 hover:underline transition-colors font-sans font-medium leading-normal"
      >
        {{ link.name }}
      </RouterLink>

      <!-- ✅ Only show Register/Login if allowed -->
      <template v-if="showAuthLinks">
        <RouterLink
          @click="toggleRegAndLog"
          to="/register"
          class="flex items-center px-3 py-1 text-white hover:text-gray-400 underline-offset-4 hover:underline transition-colors font-sans font-medium leading-normal"
        >
          Register
        </RouterLink>
        <RouterLink
          @click="toggleRegAndLog"
          to="/login"
          class="flex items-center px-3 py-1 text-white hover:text-gray-400 underline-offset-4 hover:underline transition-colors font-sans font-medium leading-normal"
        >
          Login
        </RouterLink>
      </template>

      <!-- ✅ Show logout if logged in -->
      <template v-else-if="user">
        <button
          @click="showLogoutModal = true"
          class="flex items-center px-3 py-1 rounded-md bg-white text-red-500 font-medium leading-normal transition hover:bg-red-500 hover:text-white"
        >
          Logout
        </button>
      </template>
    </div>
  </div>

  <!-- For small screen -->
  <div :class="newNav ? 'hidden' : 'flex flex-col'">
    <div
      class="bg-[#00296B] sticky top-0 max-sm:flex justify-between items-center px-5 hidden opacity-90 z-50"
>
      <img src="../assets/Logo_4png-removebg-preview.png" alt="DermAI" class="h-20" />
      <button
        @click="toggleMenu"
        class="sm:hidden text-white text-3xl focus:outline-none"
      >
        ☰
      </button>
    </div>

    <!-- side-nav -->
    <div
      class="fixed top-0 left-0 w-full h-full bg-[#00296b] text-white transform transition-transform duration-300 z-50 justify-between"
      :class="{
        'translate-y-0 flex flex-col': isOpen,
        '-translate-y-full hidden': !isOpen,
      }"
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

        <!-- ✅ Show Register/Login if logged out -->
        <template v-if="showAuthLinks">
          <RouterLink
            @click="toggleRegAndLog"
            to="/register"
            class="text-lg font-semibold border-2 border-white rounded-full px-4 py-1.5 text-center hover:bg-white hover:text-black transition-colors w-35"
          >
            Register
          </RouterLink>
          <RouterLink
            @click="toggleRegAndLog"
            to="/login"
            class="text-lg font-semibold border-2 border-white rounded-full px-4 py-1.5 text-center hover:bg-white hover:text-black transition-colors w-35"
          >
            Login
          </RouterLink>
        </template>

        <!-- ✅ Show logout if logged in -->
        <template v-else-if="user">
          <button
            @click="showLogoutModal = true"
            class="text-lg font-semibold border-2 border-white rounded-full px-4 py-1.5 text-center hover:bg-white hover:text-black transition-colors w-35"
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
      <svg
        xmlns="http://www.w3.org/2000/svg"
        fill="none"
        viewBox="0 0 24 24"
        stroke-width="1.5"
        stroke="currentColor"
        class="w-7 h-7 text-white"
      >
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          d="m4.5 18.75 7.5-7.5 7.5 7.5"
        />
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          d="m4.5 12.75 7.5-7.5 7.5 7.5"
        />
      </svg>
    </button>
    </div>
  </div>

  <!-- ✅ Logout Confirmation Modal -->
  <div
    v-if="showLogoutModal"
    class="fixed inset-0 bg-black/50 flex items-center justify-center z-50"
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

  <!-- Navbar for register and login back button -->
  <div
    class="bg-[#00296B] sticky px-5 items-center opacity-90"
    :class="newNav ? 'flex' : 'hidden'"
  >
    <img src="../assets/Logo_4png-removebg-preview.png" alt="DermAI" class="logo" />

    <RouterLink
      to="/"
      class="ml-auto text-white hover:text-gray-400 transition-colors"
      @click="toggleRegAndLog"
    >
      <svg
        xmlns="http://www.w3.org/2000/svg"
        fill="none"
        viewBox="0 0 24 24"
        stroke-width="1.5"
        stroke="currentColor"
        class="w-6 h-6"
      >
        <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 19.5 8.25 12l7.5-7.5" />
      </svg>
    </RouterLink>
  </div>
  
</template>
