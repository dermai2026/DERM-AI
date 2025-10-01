<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import { supabase } from "@/supabase"; // ✅ Supabase client

const email = ref("");
const password = ref("");
const router = useRouter();

// Email + Password Login
const login = async () => {
  try {
    const { data, error } = await supabase.auth.signInWithPassword({
      email: email.value,
      password: password.value,
    });

    if (error) throw error;

    alert("Logged in successfully!");
    router.push("/home"); // or /dashboard
  } catch (error) {
    console.error("Login error:", error.message);
    alert(error.message);
  }
};

// Google Login
const loginWithGoogle = async () => {
  try {
    const { data, error } = await supabase.auth.signInWithOAuth({
      provider: "google",
      options: {
        redirectTo: "http://localhost:5173/home", // update for production
      },
    });

    if (error) throw error;

    // Supabase will redirect automatically after Google OAuth
    console.log("Google login started:", data);
  } catch (error) {
    console.error("Google login error:", error.message);
    alert(error.message);
  }
};
</script>

<template>
  <!-- Log In -->
  <div>
    <!-- Title -->
    <div class="flex flex-col space-y-7 items-center justify-between py-5 xl:py-10">
      <div class="flex text-7xl space-x-1 font-extrabold font-sans max-sm:text-6xl">
        <p class="text-[#0064ef]">Log</p>
        <p>In</p>
      </div>
    </div>

    <!-- Email -->
    <div class="flex justify-center">
      <input 
        v-model="email"
        type="email" 
        placeholder="Email Address"
        class="w-96 px-6 py-3 text-lg font-semibold text-gray-500 border-2 border-gray-200 rounded-full 
               shadow-[0_5px_5px_rgba(0,0,0,0.3)] focus:outline-none focus:ring-4 focus:ring-blue-400 max-sm:text-base max-sm:w-70"
      />
    </div>

    <!-- Password -->
    <div class="flex justify-center py-10">
      <input 
        v-model="password"
        type="password" 
        placeholder="Password"
        class="w-96 px-6 py-3 text-lg font-semibold text-gray-500 border-2 border-gray-200 rounded-full 
               shadow-[0_5px_5px_rgba(0,0,0,0.3)] focus:outline-none focus:ring-4 focus:ring-blue-400 max-sm:text-base max-sm:w-70"
      />
    </div>

    <!-- Log In Button -->
    <div class="flex justify-center py-2">
      <button 
        @click="login"
        class="w-30 py-2 px-2 font-bold bg-blue-500 hover:bg-blue-700 text-white text-lg border-3 border-blue-700 rounded-full max-sm:text-base">
        Log In
      </button>
    </div>

    <!-- Divider -->
    <div class="flex items-center justify-center py-4">
      <div class="flex items-center w-64">
        <div class="flex-grow border-t border-gray-400"></div>
        <span class="px-3 text-gray-400 font-semibold">or</span>
        <div class="flex-grow border-t border-gray-400"></div>
      </div>
    </div>

    <!-- Register Button -->
    <div class="flex justify-center py-2">
      <router-link
        to="/register"
        class="text-center w-60 py-2 font-bold text-lg bg-gray-100 hover:bg-gray-300 text-gray-700 border-2 border-gray-700 rounded-full max-sm:text-base max-sm:w-50">
        Register Now
      </router-link>
    </div>

    <!-- Google Button -->
    <div class="flex justify-center py-3">
      <button 
        @click="loginWithGoogle"
        class="flex items-center gap-2 w-60 py-2 justify-center bg-gray-100 hover:bg-gray-300 font-bold text-lg text-gray-700 border-2 border-gray-700 rounded-full max-sm:text-base max-sm:w-50">
        <img 
          src="/src/components/icons/google_logo.svg" 
          alt="Google Logo" 
          class="w-6 h-6"
        />
        Sign In with Google
      </button>
    </div>
  </div>
</template>
