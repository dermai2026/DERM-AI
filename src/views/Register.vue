<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import { supabase } from "@/supabase";
import TermsModal from "../views/PrivacyNotice.vue";

const email = ref("");
const password = ref("");
const confirmPassword = ref("");
const acceptedTerms = ref(false);
const showTerms = ref(false);

const router = useRouter();

// Email + Password Registration
const register = async () => {
  if (!acceptedTerms.value) {
    alert("Please accept the Terms and Privacy Policy.");
    return;
  }
  if (password.value !== confirmPassword.value) {
    alert("Passwords do not match!");
    return;
  }
  try {
    const { data, error } = await supabase.auth.signUp({
      email: email.value,
      password: password.value,
    });

    if (error) throw error;

    alert("Account created! Check your email for a confirmation link.");
    router.push("/login");
  } catch (error) {
    console.error("Supabase registration error:", error.message);
    alert(error.message);
  }
};

// Google Sign Up
const registerWithGoogle = async () => {
  if (!acceptedTerms.value) {
    alert("Please accept the Terms and Privacy Policy.");
    return;
  }
  try {
    const { data, error } = await supabase.auth.signInWithOAuth({
      provider: "google",
      options: {
        redirectTo: "https://dermai-woad.vercel.app/home",
      },
    });

    if (error) throw error;

    console.log("Google Sign Up started:", data);
  } catch (error) {
    console.error("Google sign up error:", error.message);
    alert(error.message);
  }
};

const handleAccept = () => {
  acceptedTerms.value = true;
  showTerms.value = false;
};

const handleDecline = () => {
  acceptedTerms.value = false;
  showTerms.value = false;
};
</script>

<template>
  <div class="xl:p-10 min-sm:p-3 max-sm:p-2 justify-center">
    <!-- Title -->
    <div class="flex flex-col items-center space-y-2 min-sm:space-y-1">
      <div class="flex text-7xl space-x-2 font-extrabold font-sans min-sm:text-6xl">
        <p class="text-[#0064ef]">Register</p>
      </div>
      <p class="flex text-7xl font-extrabold font-sans max-sm:text-6xl min-sm:text-6xl">
        Now!
      </p>
    </div>

    <!-- Email -->
    <div class="flex justify-center pt-10 max-sm:pt-5 min-sm:pt-6">
      <input
        v-model="email"
        type="email"
        placeholder="Email Address"
        class="w-96 px-6 py-3 text-lg font-semibold text-gray-500 border-2 border-gray-200 rounded-full 
               shadow-[0_5px_5px_rgba(0,0,0,0.3)] focus:outline-none focus:ring-4 focus:ring-blue-400 
               max-sm:text-base max-sm:w-65 min-sm:text-base min-sm:w-75"
      />
    </div>

    <!-- Password -->
    <div class="flex justify-center pt-8 max-sm:pt-3 min-sm:pt-4">
      <input
        v-model="password"
        type="password"
        placeholder="Password"
        class="w-96 px-6 py-3 text-lg font-semibold text-gray-500 border-2 border-gray-200 rounded-full 
               shadow-[0_5px_5px_rgba(0,0,0,0.3)] focus:outline-none focus:ring-4 focus:ring-blue-400 
               max-sm:text-base max-sm:w-65 min-sm:text-base min-sm:w-75"
      />
    </div>

    <!-- Confirm Password -->
    <div class="flex justify-center pt-10 max-sm:pt-5 min-sm:pt-4">
      <input
        v-model="confirmPassword"
        type="password"
        placeholder="Confirm Password"
        class="w-96 px-6 py-3 text-lg font-semibold text-gray-500 border-2 border-gray-200 rounded-full 
               shadow-[0_5px_5px_rgba(0,0,0,0.3)] focus:outline-none focus:ring-4 focus:ring-blue-400 
               max-sm:text-base max-sm:w-65 min-sm:text-base min-sm:w-75"
      />
    </div>

    <!-- Terms & Privacy -->
    <div class="flex justify-center items-center text-sm text-gray-400 pt-4 max-sm:text-sm min-sm:text-base">
      <input v-model="acceptedTerms" type="checkbox" class="mr-2 accent-blue-600 transform scale-150" />
      <p>I accept the</p>
      <button @click="showTerms = true" class="px-1 text-blue-600 hover:underline">
        Terms & Privacy Policy
      </button>
    </div>

    <!-- Include the modal -->
    <TermsModal
      :show="showTerms"
      @accepted="handleAccept"
      @declined="handleDecline"
    />

    <!-- Register Button -->
    <div class="flex justify-center pt-5 max-sm:pt-6 min-sm:pt-4">
      <button
        @click="register"
        class="px-6 py-2 font-bold w-70 bg-blue-500 hover:bg-blue-700 text-white text-lg border-2 border-blue-800 rounded-full 
               max-sm:text-base max-sm:w-45 max-sm:p-3 min-sm:text-base min-sm:w-50 min-sm:p-3"
      >
        Register
      </button>
    </div>

    <!-- Google Sign Up -->
    <div class="flex justify-center py-5">
      <button
        @click="registerWithGoogle"
        class="flex items-center gap-2 w-60 py-2 justify-center bg-gray-100 hover:bg-gray-300 font-bold text-lg text-gray-700 
               border-2 border-gray-700 rounded-full max-sm:text-base max-sm:w-50"
      >
        <img src="/src/components/icons/google_logo.svg" alt="Google Logo" class="w-6 h-6" />
        Sign Up with Google
      </button>
    </div>

    <!-- Already Have Account -->
    <div class="flex justify-center text-center pt-5 max-sm:pt-4 sm:pt-4">
      <router-link
        to="/login"
        class="px-8 py-2 w-80 font-bold bg-gray-100 text-gray-700 text-lg border-2 border-gray-500 rounded-full 
               hover:bg-gray-300 max-sm:text-base max-sm:w-45 max-sm:p-3 min-sm:text-base min-sm:w-50 min-sm:p-3"
      >
        I Have An Account
      </router-link>
    </div>
  </div>
</template>
