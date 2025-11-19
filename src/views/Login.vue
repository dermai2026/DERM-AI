<script setup>
import { ref, onMounted, onUnmounted } from "vue";
import { useRouter } from "vue-router";
import { supabase } from "@/supabase";

const email = ref(""); // User email
const password = ref(""); // User password
const showPassword = ref(false); // Toggle password visibility
const isLoading = ref(false); // Loading state
const showPrivacy = ref(false); // Show Privacy Policy modal
const showTerms = ref(false); // Show Terms of Service modal
const showDevModal = ref(false); // Show Development modal
const router = useRouter(); // Vue Router instance

onMounted(() => {
  document.body.style.overflow = 'hidden';
  document.documentElement.style.overflow = 'hidden';
});

onUnmounted(() => {
  document.body.style.overflow = '';
  document.documentElement.style.overflow = '';
});

// Email & Password Login
const login = async () => {
  if (!email.value || !password.value) {
    alert("Please fill in all fields");
    return;
  }

  isLoading.value = true;
  try {
    const { data, error } = await supabase.auth.signInWithPassword({
      email: email.value,
      password: password.value,
    });

    if (error) throw error;

    alert("Logged in successfully!");
    router.push("/home");
  } catch (error) {
    console.error("Login error:", error.message);
    alert(error.message);
  } finally {
    isLoading.value = false;
  }
};

// Google Login
const loginWithGoogle = async () => {
  isLoading.value = true;
  try {
    const redirectUrl = import.meta.env.DEV 
      ? 'http://localhost:5173/home'
      : 'https://dermai-woad.vercel.app/home';

    const { data, error } = await supabase.auth.signInWithOAuth({
      provider: "google",
      options: {
        redirectTo: redirectUrl,
      },
    });

    if (error) throw error;

    console.log("Google login started:", data);
  } catch (error) {
    console.error("Google login error:", error.message);
    alert(error.message);
  } finally {
    isLoading.value = false;
  }
};

// Handle Forgot Password click
const handleForgotPassword = (e) => {
  e.preventDefault();
  showDevModal.value = true;
};

// Handle Enter key press
const handleKeyPress = (event) => {
  if (event.key === 'Enter') {
    login();
  }
};
</script>

<template>
  <div
    class="fixed inset-0 w-screen h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 via-white to-blue-50 overflow-hidden pt-12 md:pt-16">
    <div class="w-full h-full flex items-center justify-center px-3 py-4 overflow-y-auto">
      <div class="w-full max-w-4xl mx-auto">
        <div class="bg-white rounded-3xl shadow-2xl border border-gray-100 overflow-hidden w-full max-w-4xl">
          <div class="grid md:grid-cols-2 gap-0">

            <!-- Left Column - Branding (Hidden on mobile) -->
            <div
              class="hidden md:flex flex-col justify-center items-center bg-gradient-to-br from-[#0E67F6] to-[#3F86F9] p-6 lg:p-8 text-white">
              <div class="space-y-3 lg:space-y-4 text-center max-w-xs">
                <div class="flex justify-center text-3xl lg:text-4xl xl:text-5xl font-extrabold">
                  <p class="text-white">Derm</p>
                  <p class="text-blue-200">AI</p>
                </div>
                <p class="text-sm lg:text-base xl:text-lg font-semibold text-blue-100">
                  AI that cares for your skin
                </p>
                <div class="w-12 lg:w-16 h-1 bg-white/50 mx-auto rounded-full"></div>
                <p class="text-xs lg:text-sm text-blue-100 leading-relaxed">
                  Get instant insights into your skin health with advanced AI technology.
                  Your journey to better skin starts here.
                </p>
              </div>
            </div>

            <!-- Right Column - Login Form -->
            <div class="p-5 sm:p-6 lg:p-7 space-y-2.5 lg:space-y-3">

                <!-- Title (Mobile only) -->
                <div class="md:hidden flex flex-col items-center space-y-1 mb-3">
                  <div class="flex text-3xl sm:text-4xl space-x-2 font-extrabold font-sans">
                    <p class="text-[#0E67F6]">Log</p>
                    <p class="text-gray-900">In</p>
                  </div>
                  <p class="text-gray-500 text-xs sm:text-sm">Welcome back to DermAI</p>
                </div>

                <!-- Desktop Title -->
                <div class="hidden md:block text-center mb-3">
                  <h2 class="text-xl lg:text-2xl xl:text-3xl font-bold text-gray-900">Welcome Back</h2>
                  <p class="text-gray-500 text-xs lg:text-sm mt-1">Sign in to continue to DermAI</p>
                </div>

                <!-- Email input -->
                <div class="space-y-1">
                  <label class="text-xs sm:text-sm font-semibold text-gray-700 ml-1">Email Address</label>
                  <input v-model="email" type="email" placeholder="Enter your email" @keypress="handleKeyPress" class="w-full px-3 sm:px-4 py-2 sm:py-2.5 text-sm lg:text-base font-medium text-gray-700 bg-gray-50 border-2 border-gray-200 rounded-xl
                       focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-transparent transition-all duration-200
                       hover:border-gray-300" />
                </div>
                <!-- Password input -->
                <div class="space-y-1">
                  <label class="text-xs sm:text-sm font-semibold text-gray-700 ml-1">Password</label>
                  <div class="relative">
                    <input v-model="password" :type="showPassword ? 'text' : 'password'"
                      placeholder="Enter your password" @keypress="handleKeyPress" class="w-full px-3 sm:px-4 py-2 sm:py-2.5 text-sm lg:text-base font-medium text-gray-700 bg-gray-50 border-2 border-gray-200 rounded-xl
                         focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-transparent transition-all duration-200
                         hover:border-gray-300 pr-10" />
                    <button type="button" @click="showPassword = !showPassword"
                      class="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-700 transition-colors">
                      <svg v-if="!showPassword" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24"
                        stroke-width="1.5" stroke="currentColor" class="w-4 h-4 lg:w-5 lg:h-5">
                        <path stroke-linecap="round" stroke-linejoin="round"
                          d="M2.036 12.322a1.012 1.012 0 010-.639C3.423 7.51 7.36 4.5 12 4.5c4.638 0 8.573 3.007 9.963 7.178.07.207.07.431 0 .639C20.577 16.49 16.64 19.5 12 19.5c-4.638 0-8.573-3.007-9.963-7.178z" />
                        <path stroke-linecap="round" stroke-linejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                      </svg>
                      <svg v-else xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5"
                        stroke="currentColor" class="w-4 h-4 lg:w-5 lg:h-5">
                        <path stroke-linecap="round" stroke-linejoin="round"
                          d="M3.98 8.223A10.477 10.477 0 001.934 12C3.226 16.338 7.244 19.5 12 19.5c.993 0 1.953-.138 2.863-.395M6.228 6.228A10.45 10.45 0 0112 4.5c4.756 0 8.773 3.162 10.065 7.498a10.523 10.523 0 01-4.293 5.774M6.228 6.228L3 3m3.228 3.228l3.65 3.65m7.894 7.894L21 21m-3.228-3.228l-3.65-3.65m0 0a3 3 0 10-4.243-4.243m4.242 4.242L9.88 9.88" />
                      </svg>
                    </button>
                  </div>
                </div>

                <!-- Forgot Password -->
                <div class="flex justify-end">
                  <a href="#" @click="handleForgotPassword"
                    class="text-xs lg:text-sm text-blue-600 hover:text-blue-700 font-medium transition-colors">
                    Forgot Password?
                  </a>
                </div>

                <!-- Login button -->
                <div class="pt-0.5">
                  <button @click="login" :disabled="isLoading" class="w-full py-2 sm:py-2.5 px-6 font-bold bg-gradient-to-r from-[#3F86F9] to-[#0E67F6] hover:from-[#0E67F6] hover:to-[#3F86F9] 
                       text-white text-sm lg:text-base rounded-xl transition-all duration-300 
                       transform hover:scale-[1.02] shadow-lg hover:shadow-xl
                       disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none">
                    <span v-if="!isLoading">Log In</span>
                    <span v-else class="flex items-center justify-center gap-2">
                      <svg class="animate-spin h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none"
                        viewBox="0 0 24 24">
                        <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4">
                        </circle>
                        <path class="opacity-75" fill="currentColor"
                          d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z">
                        </path>
                      </svg>
                      Logging in...
                    </span>
                  </button>
                </div>

                <!-- Divider -->
                <div class="flex items-center justify-center py-0.5">
                  <div class="flex items-center w-full">
                    <div class="flex-grow border-t border-gray-300"></div>
                    <span class="px-3 text-gray-500 font-medium text-xs lg:text-sm">or</span>
                    <div class="flex-grow border-t border-gray-300"></div>
                  </div>
                </div>

                <!-- Google button -->
                <div>
                  <button @click="loginWithGoogle" :disabled="isLoading" class="flex items-center gap-2 w-full py-2 sm:py-2.5 justify-center bg-white hover:bg-gray-50 font-semibold text-sm lg:text-base 
                       text-gray-700 border-2 border-gray-300 rounded-xl transition-all duration-200
                       hover:border-gray-400 hover:shadow-md disabled:opacity-50 disabled:cursor-not-allowed">
                    <img src="/src/components/icons/google_logo.svg" alt="Google Logo" class="w-4 h-4 lg:w-5 lg:h-5" />
                    Sign in with Google
                  </button>
                </div>

                <!-- Register Link -->
                <div class="text-center pt-0.5">
                  <p class="text-gray-600 text-xs lg:text-sm">
                    Don't have an account?
                    <router-link to="/register"
                      class="text-blue-600 hover:text-blue-700 font-semibold ml-1 transition-colors">
                      Register Now
                    </router-link>
                  </p>
                </div>

                <!-- Terms and Privacy -->
                <div class="text-center pt-1.5 border-t border-gray-200">
                  <p class="text-[10px] lg:text-xs text-gray-500 leading-relaxed px-1">
                    By continuing, you agree to DermAI's
                    <button @click="showTerms = true"
                      class="text-blue-600 hover:text-blue-700 font-medium transition-colors underline">
                      Terms of Service
                    </button>
                    and
                    <button @click="showPrivacy = true"
                      class="text-blue-600 hover:text-blue-700 font-medium transition-colors underline">
                      Privacy Policy
                    </button>
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Development Modal -->
      <div v-if="showDevModal" class="fixed inset-0 bg-black/70 backdrop-blur-sm flex justify-center items-center z-50 p-4"
        @click.self="showDevModal = false">
        <div class="bg-white rounded-3xl max-w-md w-full shadow-2xl overflow-hidden animate-[fadeIn_0.2s_ease-out]">
          <div class="bg-gradient-to-r from-yellow-500 to-orange-500 p-6 flex justify-between items-center">
            <div class="flex items-center gap-3">
              <div class="bg-white/20 rounded-full p-2">
                <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                </svg>
              </div>
              <h2 class="text-2xl font-bold text-white">In Development</h2>
            </div>
            <button @click="showDevModal = false" class="text-white hover:bg-white/20 rounded-full p-2 transition-colors">
              <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
          <div class="p-8 text-center space-y-4">
            <div class="flex justify-center">
              <div class="bg-yellow-100 rounded-full p-4">
                <svg xmlns="http://www.w3.org/2000/svg" class="h-16 w-16 text-yellow-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                </svg>
              </div>
            </div>
            <div class="space-y-2">
              <h3 class="text-xl font-bold text-gray-900">Feature Coming Soon</h3>
              <p class="text-gray-600 leading-relaxed">
                Password reset functionality is currently under development. We're working hard to bring you this feature soon!
              </p>
            </div>
          </div>
          <div class="border-t border-gray-200 p-4 bg-gray-50">
            <button @click="showDevModal = false"
              class="w-full py-3 bg-gradient-to-r from-yellow-500 to-orange-500 text-white font-semibold rounded-2xl hover:shadow-lg transition-all">
              Got it!
            </button>
          </div>
        </div>
      </div>

      <!-- Terms of Service Modal -->
      <div v-if="showTerms" class="fixed inset-0 bg-black/70 backdrop-blur-sm flex justify-center items-center z-50 pt-20 p-4"
        @click.self="showTerms = false">
        <div class="bg-white rounded-3xl max-w-3xl w-full shadow-2xl overflow-hidden max-h-[85vh] flex flex-col">
          <div class="bg-gradient-to-r from-[#0E67F6] to-[#3F86F9] p-6 flex justify-between items-center">
            <h2 class="text-2xl md:text-3xl font-bold text-white">Terms of Service</h2>
            <button @click="showTerms = false" class="text-white hover:bg-white/20 rounded-full p-2 transition-colors">
              <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24"
                stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
          <div class="p-6 md:p-8 overflow-y-auto text-gray-700 space-y-4">
            <p class="text-sm text-gray-500 italic">Last updated: November 12, 2025</p>
            <section class="space-y-2">
              <h3 class="text-xl font-bold text-gray-900">1. Acceptance of Terms</h3>
              <p class="leading-relaxed">By accessing and using DermAI, you accept and agree to be bound by the terms
                and provision of this agreement.</p>
            </section>
            <section class="space-y-2">
              <h3 class="text-xl font-bold text-gray-900">2. Service Description</h3>
              <p class="leading-relaxed">DermAI is a research-based AI tool that provides preliminary insights into skin
                health.</p>
            </section>
            <section class="space-y-2">
              <h3 class="text-xl font-bold text-gray-900">3. Medical Disclaimer</h3>
              <p class="leading-relaxed">
                DermAI does not provide medical advice, diagnosis, or treatment. Always seek the advice of your
                physician or
                other qualified health provider with any questions you may have regarding a medical condition. Never
                disregard
                professional medical advice or delay in seeking it because of something you have read or learned through
                DermAI.
              </p>
            </section>

            <section class="space-y-2">
              <h3 class="text-xl font-bold text-gray-900">4. User Responsibilities</h3>
              <p class="leading-relaxed">
                You agree to provide accurate information, maintain the security of your account, and use the service in
                compliance with all applicable laws and regulations. You are responsible for all activities that occur
                under
                your account.
              </p>
            </section>

            <section class="space-y-2">
              <h3 class="text-xl font-bold text-gray-900">5. Limitation of Liability</h3>
              <p class="leading-relaxed">
                DermAI and its creators shall not be liable for any indirect, incidental, special, consequential, or
                punitive
                damages resulting from your use of or inability to use the service. We do not guarantee the accuracy,
                reliability,
                or completeness of any content provided through the service.
              </p>
            </section>

            <section class="space-y-2">
              <h3 class="text-xl font-bold text-gray-900">6. Changes to Terms</h3>
              <p class="leading-relaxed">
                We reserve the right to modify these terms at any time. Your continued use of DermAI after any such
                changes
                constitutes your acceptance of the new terms.
              </p>
            </section>
          </div>
          <div class="border-t border-gray-200 p-4 bg-gray-50">
            <button @click="showTerms = false"
              class="w-full py-3 bg-gradient-to-r from-[#3F86F9] to-[#0E67F6] text-white font-semibold rounded-2xl hover:shadow-lg transition-all">
              I Understand
            </button>
          </div>
        </div>
      </div>

      <!-- Privacy Policy Modal -->
      <div v-if="showPrivacy"
        class="fixed inset-0 bg-black/70 backdrop-blur-sm flex justify-center items-center z-50 pt-20 p-4"
        @click.self="showPrivacy = false">
        <div class="bg-white rounded-3xl max-w-3xl w-full shadow-2xl overflow-hidden max-h-[85vh] flex flex-col">
          <div class="bg-gradient-to-r from-[#0E67F6] to-[#3F86F9] p-6 flex justify-between items-center">
            <h2 class="text-2xl md:text-3xl font-bold text-white">Privacy Policy</h2>
            <button @click="showPrivacy = false"
              class="text-white hover:bg-white/20 rounded-full p-2 transition-colors">
              <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24"
                stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
          <div class="p-6 md:p-8 overflow-y-auto text-gray-700 space-y-4">
            <p class="text-sm text-gray-500 italic">Last updated: November 12, 2025</p>
            <section class="space-y-2">
              <h3 class="text-xl font-bold text-gray-900">1. Information We Collect</h3>
              <p class="leading-relaxed">
                We collect information you provide directly to us, including your email address, account credentials,
                and
                images you upload for skin analysis. We also collect usage data and device information when you interact
                with our service.
              </p>
            </section>

            <section class="space-y-2">
              <h3 class="text-xl font-bold text-gray-900">2. How We Use Your Information</h3>
              <p class="leading-relaxed">
                Your information is used to provide and improve our AI skin analysis service, maintain your account,
                communicate with you about the service, and conduct research to enhance our algorithms. Images uploaded
                are processed by our AI model and may be used anonymously to improve our service.
              </p>
            </section>

            <section class="space-y-2">
              <h3 class="text-xl font-bold text-gray-900">3. Data Security</h3>
              <p class="leading-relaxed">
                We implement appropriate technical and organizational measures to protect your personal information.
                However, no method of transmission over the Internet or electronic storage is 100% secure. While we
                strive to protect your data, we cannot guarantee its absolute security.
              </p>
            </section>

            <section class="space-y-2">
              <h3 class="text-xl font-bold text-gray-900">4. Image Data</h3>
              <p class="leading-relaxed">
                Images you upload are stored securely and used solely for providing skin analysis results. We do not
                share your images with third parties without your explicit consent. You may request deletion of your
                images at any time by contacting us.
              </p>
            </section>

            <section class="space-y-2">
              <h3 class="text-xl font-bold text-gray-900">5. Third-Party Services</h3>
              <p class="leading-relaxed">
                We use third-party services (such as authentication providers) that may collect information used to
                identify you. These services have their own privacy policies governing their use of information.
              </p>
            </section>

            <section class="space-y-2">
              <h3 class="text-xl font-bold text-gray-900">6. Your Rights</h3>
              <p class="leading-relaxed">
                You have the right to access, correct, or delete your personal information. You may also object to
                processing or request data portability. To exercise these rights, please contact us at
                privacy@dermai.com.
              </p>
            </section>

            <section class="space-y-2">
              <h3 class="text-xl font-bold text-gray-900">7. Changes to Privacy Policy</h3>
              <p class="leading-relaxed">
                We may update this privacy policy from time to time. We will notify you of any changes by posting the
                new privacy policy on this page and updating the "Last updated" date.
              </p>
            </section>

            <section class="space-y-2">
              <h3 class="text-xl font-bold text-gray-900">8. Contact Us</h3>
              <p class="leading-relaxed">
                If you have any questions about this privacy policy, please contact us at privacy@dermai.com or through
                our contact form.
              </p>
            </section>
          </div>
          <div class="border-t border-gray-200 p-4 bg-gray-50">
            <button @click="showPrivacy = false"
              class="w-full py-3 bg-gradient-to-r from-[#3F86F9] to-[#0E67F6] text-white font-semibold rounded-2xl hover:shadow-lg transition-all">
              I Understand
            </button>
          </div>
        </div>
      </div>
    </div>
</template>