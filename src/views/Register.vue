<script setup>
import Login from './Login.vue';
</script>

<template>
  <!-- Register -->
  <div class="xl:p-10 min-sm:p-3 max-sm:p-2 justify-center">
    <!-- Title -->
    <div class="flex flex-col items-center space-y-2 min-sm:space-y-1">
      <div class="flex text-7xl space-x-2 font-extrabold font-sans min-sm:text-6xl">
        <p class="text-[#0064ef] max-sm:text-6xl text-7xl">Register</p>
      </div>
         <p class="flex text-7xl font-extrabold font-sans max-sm:text-6xl min-sm:text-6xl">Now!</p>
    </div>

    <!-- Username -->
    <div class="flex justify-center pt-10 max-sm:pt-5 min-sm:pt-6">
      <input 
        type="text" 
        placeholder="Username or Email Address"
        class="w-96 px-6 py-3 text-lg font-semibold text-gray-500 border-2 border-gray-200 rounded-full 
               shadow-[0_5px_5px_rgba(0,0,0,0.3)] focus:outline-none focus:ring-4 focus:ring-blue-400 max-sm:text-base max-sm:w-65 min-sm:text-base min-sm:w-75"
      />
    </div>

    <!-- Email note -->
    <div class="flex justify-center text-xs text-gray-400 pt-3 max-sm:text-md  min-sm:text-sm">
      <p>Please enter a valid email address,</p>
    </div>
    <div class="flex justify-center text-xs text-gray-400 max-sm:text-md  min-sm:text-sm">
      <p>The link with register confirmation will be sent to it</p>
    </div>

    <!-- Password -->
    <div class="flex justify-center pt-8 max-sm:pt-3 min-sm:pt-4">
      <input 
        type="text" 
        placeholder="Password"
        class="w-96 px-6 py-3 text-lg font-semibold text-gray-500 border-2 border-gray-200 rounded-full 
               shadow-[0_5px_5px_rgba(0,0,0,0.3)] focus:outline-none focus:ring-4 focus:ring-blue-400 max-sm:text-base max-sm:w-65 min-sm:text-base min-sm:w-75"
      />
    </div>

    <!-- Confirm Password -->
    <div class="flex justify-center pt-10 max-sm:pt-5 min-sm:pt-4">
      <input 
        type="text" 
        placeholder="Confirm Password"
        class="w-96 px-6 py-3 text-lg font-semibold text-gray-500 border-2 border-gray-200 rounded-full 
               shadow-[0_5px_5px_rgba(0,0,0,0.3)] focus:outline-none focus:ring-4 focus:ring-blue-400b max-sm:text-base max-sm:w-65 min-sm:text-base min-sm:w-75"
      />
    </div>

    <!-- Terms & Privacy -->
    <div class="flex justify-center items-center text-sm text-gray-400 pt-4 max-sm:text-sm min-sm:text-base">
      <input type="checkbox" class="mr-2 accent-blue-600 transform scale-150" />
      <p>I accept the</p>
      <a href="/" target="_blank" class="px-1 text-blue-600 hover:underline">Terms of Use</a>
      <p>and</p>
      <a href="/" target="_blank" class="px-1 text-blue-600 hover:underline">Privacy Policy</a>
    </div>

    <!-- Buttons -->
    <div class="flex justify-center pt-5 max-sm:pt-6 min-sm:pt-4">
      <button class="px-6 py-2 font-bold w-70 bg-blue-500 hover:bg-blue-700 text-white text-lg border-2 border-blue-800 rounded-full max-sm:text-base max-sm:w-45 max-sm:p-3 min-sm:text-base min-sm:w-50 min-sm:p-3">
        Register
      </button>
    </div>
    <div class="flex justify-center text-center pt-5 max-sm:pt-4 sm:pt-4">
        <router-link to="/login" class="px-8 py-2 w-70 font-bold bg-gray-100 text-gray-700 text-lg border-2 border-gray-500 rounded-full hover:bg-gray-300 max-sm:text-base max-sm:w-45 max-sm:p-3 min-sm:text-base min-sm:w-50 min-sm:p-3">
        I Have An Account
        </router-link>
    </div>
  </div>
</template>