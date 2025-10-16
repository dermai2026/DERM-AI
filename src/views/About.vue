<script setup>

</script>

<template>
  
  <!-- <img src="/src/assets/About_us.png" alt="About Us Header" class="border-b-10 border-b-[#0051D5] w-screen"/>

<div class="item-center flex justify-center mt-[3vw]">
  <div class="text-center justtify-center text-[4vw] text-white bg-[#00296b] w-[90vw] font-bold rounded-2xl p-[0.5vw] mt-[2vw] z-50">
    <p>ABOUT US</p>
  </div>
</div>

<div class="w-screen bg-blue-700 p-5 mt-[4vw]">
  <div class="text-center justtify-center text-[3vw] text-white">
    <p>DERM-AI: Real-Time Skin Disease</p>
    <p>Detection and Diagnosis</p>
  </div>
</div> -->

<section class="relative w-full bg-blue-800 h-[30vw] flex justify-center items-end">
  <!-- Title -->
  <h1 class="absolute top-[5vw] text-white text-[3.5vw] font-extrabold z-20">ABOUT US</h1>

  <!-- Image overlapping -->
  <div class="absolute bottom-[-18vw] flex justify-center w-full z-10">
    <img 
      src="/src/assets/About_us.png" 
      alt="About Us Header" 
      class="w-[80vw] rounded-2xl shadow-lg object-cover"
    />
  </div>
</section>

<section class="mt-[25vw] p-5 max-w-6xl mx-auto">
  <div class="grid grid-cols-1 sm:grid-cols-2 gap-8 items-center">
    <!-- Image (shows first on small screens) -->
    <div class="flex justify-center order-1 sm:order-2">
      <img
        src="/src/assets/logo.svg"
        alt="Our Mission and Vision"
        class="rounded-2xl shadow-lg w-full max-w-md object-cover"
      />
    </div>

    <!-- Text (shows second on small screens) -->
    <div class="text-justify bg-white/20 backdrop-blur-lg border border-white/30 shadow-lg z-40 rounded-2xl p-8 order-2 sm:order-1">
      <h2 class="text-3xl text-center font-bold mb-4 text-blue-900">History</h2>
      <p class="text-lg mb-6 text-gray-800">
        At DERM-AI, our mission is to revolutionize skin disease detection and diagnosis through cutting-edge AI technology. We are committed to providing accurate, real-time analysis to empower individuals and healthcare professionals alike.
      </p>
    </div>
  </div>
</section>


</template>


