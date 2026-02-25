<script setup>
import { ref, onMounted, onUnmounted } from "vue";
import { useRouter } from "vue-router";
import { supabase } from "@/supabase";

const email = ref("");
const password = ref("");
const confirmPassword = ref("");
const showPassword = ref(false);
const showConfirmPassword = ref(false);
const isLoading = ref(false);
const showTerms = ref(false);
const showPrivacy = ref(false);
const showEmailExistsModal = ref(false);

const router = useRouter();
const isGoogleSignup = ref(false);

onMounted(() => {
  document.body.style.overflow = 'hidden';
  document.documentElement.style.overflow = 'hidden';
});

onUnmounted(() => {
  document.body.style.overflow = '';
  document.documentElement.style.overflow = '';
});

const registerWithGoogle = async () => {
  isLoading.value = true;
  try {
    const { data, error } = await supabase.auth.signInWithOAuth({
      provider: "google",
      options: {
        redirectTo: window.location.origin + '/home',
      },
    });
    if (error) throw error;
    console.log("Google Sign Up started:", data);
  } catch (error) {
    console.error("Google sign up error:", error.message);
    alert(error.message);
  } finally {
    isLoading.value = false;
  }
};

// Email + Password Registration
const register = async () => {
  if (!email.value || !password.value || !confirmPassword.value) {
    alert("Please fill in all fields");
    return;
  }
  if (password.value !== confirmPassword.value) {
    alert("Passwords do not match!");
    return;
  }

  isLoading.value = true;

  try {
    if (isGoogleSignup.value) {
      await handleGoogleSignup();
    } else {
      const { data, error } = await supabase.auth.signUp({
        email: email.value,
        password: password.value,
      });
      if (error) throw error;

      // Supabase returns a user with identities: [] when the email is already registered
      if (data.user && data.user.identities && data.user.identities.length === 0) {
        showEmailExistsModal.value = true;
        return;
      }

      // Save privacy acceptance
      if (data.user) {
        await supabase.from('user_privacy_acceptance').insert({
          user_id: data.user.id,
          email: email.value,
          accepted_at: new Date().toISOString(),
          terms_accepted: true,
          data_processing_consent: true,
        });
      }
      router.push("/login");
    }
  } catch (error) {
    console.error("Registration error:", error.message);
    const msg = error.message?.toLowerCase() || "";
    if (
      msg.includes("user already registered") ||
      msg.includes("already registered") ||
      msg.includes("email already") ||
      msg.includes("email address is already")
    ) {
      showEmailExistsModal.value = true;
    } else {
      alert(error.message);
    }
  } finally {
    isLoading.value = false;
  }
};

// Handle Google Sign Up after privacy acceptance
const handleGoogleSignup = async () => {
  isLoading.value = true;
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
  } finally {
    isLoading.value = false;
  }
};

// Redirect to login with email pre-filled
const redirectToLogin = () => {
  showEmailExistsModal.value = false;
  router.push({ path: '/login', query: { email: email.value } });
};

// Handle Enter key press
const handleKeyPress = (event) => {
  if (event.key === 'Enter') {
    register();
  }
};
</script>

<template>
  <div
    class="fixed inset-0 w-screen h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 via-white to-blue-50 overflow-hidden pt-12 md:pt-16">
    <div class="w-full h-full flex items-center justify-center px-3 py-4 overflow-y-auto">
      <div class="w-full max-w-4xl mx-auto">
        <!-- Card Container -->
        <div class="bg-white rounded-3xl shadow-2xl border border-gray-100 overflow-hidden w-full max-w-4xl mx-auto">
          <div class="grid md:grid-cols-2 gap-0">

            <!-- Left Column - Branding -->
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
                  Join thousands of users who trust DermAI for their skin health insights.
                  Start your journey to healthier skin today.
                </p>
              </div>
            </div>

            <!-- Right Column - Register Form -->
            <div class="p-5 sm:p-6 lg:p-7 space-y-2.5 lg:space-y-3">

              <!-- Title (Mobile only) -->
              <div class="md:hidden flex flex-col items-center space-y-1 mb-3">
                <div class="flex text-3xl sm:text-4xl space-x-2 font-extrabold font-sans">
                  <p class="text-[#0E67F6]">Register</p>
                </div>
                <p class="text-gray-500 text-xs sm:text-sm">Create your DermAI account</p>
              </div>

              <!-- Desktop Title -->
              <div class="hidden md:block text-center mb-3">
                <h2 class="text-xl lg:text-2xl xl:text-3xl font-bold text-gray-900">Create Account</h2>
                <p class="text-gray-500 text-xs lg:text-sm mt-1">Join DermAI today</p>
              </div>

              <!-- Email input -->
              <div class="space-y-1">
                <label class="text-xs sm:text-sm font-semibold text-gray-700 ml-1">Email Address</label>
                <input v-model="email" type="email" placeholder="Enter your email" @keypress="handleKeyPress"
                  class="w-full px-3 sm:px-4 py-2 sm:py-2.5 text-sm lg:text-base font-medium text-gray-700 bg-gray-50 border-2 border-gray-200 rounded-xl
                         focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-transparent transition-all duration-200
                         hover:border-gray-300" />
              </div>

              <!-- Password input -->
              <div class="space-y-1">
                <label class="text-xs sm:text-sm font-semibold text-gray-700 ml-1">Password</label>
                <div class="relative">
                  <input v-model="password" :type="showPassword ? 'text' : 'password'" placeholder="Create a password"
                    @keypress="handleKeyPress"
                    class="w-full px-3 sm:px-4 py-2 sm:py-2.5 text-sm lg:text-base font-medium text-gray-700 bg-gray-50 border-2 border-gray-200 rounded-xl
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

              <!-- Confirm Password input -->
              <div class="space-y-1">
                <label class="text-xs sm:text-sm font-semibold text-gray-700 ml-1">Confirm Password</label>
                <div class="relative">
                  <input v-model="confirmPassword" :type="showConfirmPassword ? 'text' : 'password'"
                    placeholder="Confirm your password" @keypress="handleKeyPress"
                    class="w-full px-3 sm:px-4 py-2 sm:py-2.5 text-sm lg:text-base font-medium text-gray-700 bg-gray-50 border-2 border-gray-200 rounded-xl
                           focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-transparent transition-all duration-200
                           hover:border-gray-300 pr-10" />
                  <button type="button" @click="showConfirmPassword = !showConfirmPassword"
                    class="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-700 transition-colors">
                    <svg v-if="!showConfirmPassword" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24"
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

              <!-- Info Text -->
              <div class="pt-1">
                <p class="text-xs text-gray-500 text-center">
                  By registering, you will be asked to review and accept our Terms & Privacy Policy
                </p>
              </div>

              <!-- Register button -->
              <div class="pt-0.5">
                <button @click="register" :disabled="isLoading"
                  class="w-full py-2 sm:py-2.5 px-6 font-bold bg-gradient-to-r from-[#3F86F9] to-[#0E67F6] hover:from-[#0E67F6] hover:to-[#3F86F9] 
                         text-white text-sm lg:text-base rounded-xl transition-all duration-300 
                         transform hover:scale-[1.02] shadow-lg hover:shadow-xl
                         disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none">
                  <span v-if="!isLoading">Register</span>
                  <span v-else class="flex items-center justify-center gap-2">
                    <svg class="animate-spin h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none"
                      viewBox="0 0 24 24">
                      <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                      <path class="opacity-75" fill="currentColor"
                        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z">
                      </path>
                    </svg>
                    Creating account...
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
                <button @click="registerWithGoogle" :disabled="isLoading"
                  class="flex items-center gap-2 w-full py-2 sm:py-2.5 justify-center bg-white hover:bg-gray-50 font-semibold text-sm lg:text-base 
                         text-gray-700 border-2 border-gray-300 rounded-xl transition-all duration-200
                         hover:border-gray-400 hover:shadow-md disabled:opacity-50 disabled:cursor-not-allowed">
                  <img src="/src/components/icons/google_logo.svg" alt="Google Logo" class="w-4 h-4 lg:w-5 lg:h-5" />
                  Sign up with Google
                </button>
              </div>

              <!-- Login Link -->
              <div class="text-center pt-0.5">
                <p class="text-gray-600 text-xs lg:text-sm">
                  Already have an account?
                  <router-link to="/login"
                    class="text-blue-600 hover:text-blue-700 font-semibold ml-1 transition-colors">
                    Log In
                  </router-link>
                </p>
              </div>

              <!-- Quick Links -->
              <div class="text-center pt-1.5 border-t border-gray-200">
                <p class="text-[10px] lg:text-xs text-gray-500 leading-relaxed px-1">
                  <button @click="showTerms = true"
                    class="text-blue-600 hover:text-blue-700 font-medium transition-colors underline">
                    Terms of Service
                  </button>
                  ·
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

    <!-- Email Already Exists Modal -->
    <div v-if="showEmailExistsModal"
      class="fixed inset-0 bg-black/70 backdrop-blur-sm flex justify-center items-center z-50 p-4">
      <div class="bg-white rounded-3xl w-full max-w-sm shadow-2xl overflow-hidden">
        <div class="bg-gradient-to-r from-[#0E67F6] to-[#3F86F9] p-5 flex items-center gap-3">
          <div class="bg-white/20 rounded-full p-2">
            <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-white" fill="none" viewBox="0 0 24 24"
              stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <h2 class="text-lg font-bold text-white">Email Already Registered</h2>
        </div>
        <div class="p-6 text-center space-y-3">
          <p class="text-gray-700 text-sm leading-relaxed">
            The email address <span class="font-semibold text-[#0E67F6]">{{ email }}</span> is already associated
            with an account.
          </p>
          <p class="text-gray-500 text-xs">Would you like to log in instead?</p>
        </div>
        <div class="px-6 pb-6 flex flex-col gap-2">
          <button @click="redirectToLogin"
            class="w-full py-2.5 bg-gradient-to-r from-[#3F86F9] to-[#0E67F6] hover:from-[#0E67F6] hover:to-[#3F86F9] text-white font-semibold rounded-xl transition-all duration-300 shadow-md hover:shadow-lg text-sm">
            Go to Login
          </button>
          <button @click="showEmailExistsModal = false"
            class="w-full py-2.5 bg-gray-100 hover:bg-gray-200 text-gray-600 font-semibold rounded-xl transition-all duration-200 text-sm">
            Cancel
          </button>
        </div>
      </div>
    </div>

    <!-- Terms of Service Modal -->
    <div v-if="showTerms"
      class="fixed inset-0 bg-black/70 backdrop-blur-sm flex justify-center items-center pt-20 z-50 p-4"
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
              physician or other qualified health provider with any questions you may have regarding a medical
              condition. Never disregard professional medical advice or delay in seeking it because of something you
              have read or learned through DermAI.
            </p>
          </section>
          <section class="space-y-2">
            <h3 class="text-xl font-bold text-gray-900">4. User Responsibilities</h3>
            <p class="leading-relaxed">
              You agree to provide accurate information, maintain the security of your account, and use the service
              in compliance with all applicable laws and regulations. You are responsible for all activities that
              occur under your account.
            </p>
          </section>
          <section class="space-y-2">
            <h3 class="text-xl font-bold text-gray-900">5. Limitation of Liability</h3>
            <p class="leading-relaxed">
              DermAI and its creators shall not be liable for any indirect, incidental, special, consequential, or
              punitive damages resulting from your use of or inability to use the service. We do not guarantee the
              accuracy, reliability, or completeness of any content provided through the service.
            </p>
          </section>
          <section class="space-y-2">
            <h3 class="text-xl font-bold text-gray-900">6. Changes to Terms</h3>
            <p class="leading-relaxed">
              We reserve the right to modify these terms at any time. Your continued use of DermAI after any such
              changes constitutes your acceptance of the new terms.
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
      class="fixed inset-0 bg-black/70 backdrop-blur-sm flex justify-center items-center pt-20 z-50 p-4"
      @click.self="showPrivacy = false">
      <div class="bg-white rounded-3xl max-w-3xl w-full shadow-2xl overflow-hidden max-h-[85vh] flex flex-col">
        <div class="bg-gradient-to-r from-[#0E67F6] to-[#3F86F9] p-6 flex justify-between items-center">
          <h2 class="text-2xl md:text-3xl font-bold text-white">Privacy Policy</h2>
          <button @click="showPrivacy = false" class="text-white hover:bg-white/20 rounded-full p-2 transition-colors">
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
              and images you upload for skin analysis. We also collect usage data and device information when you
              interact with our service.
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