<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick, computed, watch } from "vue";
import Cropper from "cropperjs";
import "cropperjs/dist/cropper.min.css";
import axios from "axios";
import { supabase } from "@/supabase";
import { jsPDF } from "jspdf";
import logoSrc from "@/assets/Logo(BlackAi).jpg";

const showCard = ref(false);
const showResults = ref(false);
const isCameraOn = ref(false);
const videoRef = ref(null);
const fileInputRef = ref(null);
const uploadedImage = ref(null);
const tempImage = ref(null);
const showCropper = ref(false);
const isLoading = ref(false);
const skinConditions = ref([]);
const selectedDisease = ref(null);

let cropperInstance = null;
let stream = null;

const currentFacingMode = ref("environment");
const hasMultipleCameras = ref(false);

const predictions = ref(null);
const selectedFile = ref(null);
const photoCaptured = ref(false); // true after camera snapshot taken, before prediction
const hasPredicted = ref(false);  // true after a successful prediction; resets on new image

// Ref for auto-scrolling to results
const resultsRef = ref(null);
const top1Ref = ref(null);

// Loading progress
const loadingStage = ref('');
const loadingProgress = ref(0);

// Prediction duration — time taken by backend/model only (in seconds)
const predictionDuration = ref(null);

// Error handling
const errorMessage = ref('');
const showError = ref(false);

// Floating camera guidance modal message
const cameraHint = ref("");
const hintColor = ref("bg-gray-700");
let hintInterval = null;

// Terms & Conditions state
const showPrivacyNotice = ref(false);
const tncAccepted = ref(false);

// Scroll control state
// (isScrollLocked removed — was declared but never used);

// Mobile info panel state
const showMobileInfo = ref(false);

// Print confirmation modal state
const showPrintConfirm = ref(false);

const isMobile = ref(window.innerWidth <= 950);

// Accessibility: Close modals with Escape key
const handleEscapeKey = (event) => {
  if (event.key === 'Escape' && showMobileInfo.value) {
    showMobileInfo.value = false;
  }
  if (event.key === 'Escape' && showCropper.value) {
    cancelCrop();
  }
  if (event.key === 'Escape' && selectedDisease.value) {
    closeDetails();
  }
  if (event.key === 'Escape' && showPrintConfirm.value) {
    showPrintConfirm.value = false;
  }
};

// Terms & Conditions functions
const checkTNCAcceptance = () => {
  const hasAcceptedTNC = localStorage.getItem('hasAcceptedTNC');
  if (hasAcceptedTNC === 'true') {
    tncAccepted.value = true;
    showPrivacyNotice.value = false;
  } else {
    showPrivacyNotice.value = true;
  }
};

const forceShowTNC = () => {
  tncAccepted.value = false;
  showPrivacyNotice.value = true;
  stopCamera();
  stopCameraHint();
  setPageScroll(true);
};

const onAccepted = () => {
  tncAccepted.value = true;
  showPrivacyNotice.value = false;
  // Store acceptance in localStorage
  localStorage.setItem('hasAcceptedTNC', 'true');
};

const onDeclined = () => {
  stopCamera();
  stopCameraHint();
  setPageScroll(false);
  // Redirect to home or just close
  window.location.href = "/";
};

// Scroll control functions
const setPageScroll = (locked) => {
  if (locked) {
    document.documentElement.style.overflow = "hidden";
    document.body.style.overflow = "hidden";
    document.documentElement.style.height = "100%";
    document.body.style.height = "100%";
    document.documentElement.style.overscrollBehavior = "none";
    document.body.style.overscrollBehavior = "none";
  } else {
    document.documentElement.style.overflow = "";
    document.body.style.overflow = "";
    document.documentElement.style.height = "";
    document.body.style.height = "";
    document.documentElement.style.overscrollBehavior = "";
    document.body.style.overscrollBehavior = "";
  }
};

const applyResponsiveScroll = () => {
  if (showCropper.value || showPrivacyNotice.value) {
    setPageScroll(true);
    return;
  }
  // Allow scrolling on all screen sizes
  setPageScroll(false);
};

const handleResize = () => {
  isMobile.value = window.innerWidth <= 950;
  applyResponsiveScroll();
};

// Image validation
const validateImage = (file) => {
  return new Promise((resolve) => {
    const img = new Image();
    const objectUrl = URL.createObjectURL(file);

    img.onload = () => {
      URL.revokeObjectURL(objectUrl); // Fix #1: revoke after load to prevent memory leak
      const issues = [];

      if (img.width < 300 || img.height < 300) {
        issues.push('Image resolution too low. Use at least 300x300px');
      }

      if (file.size > 10 * 1024 * 1024) {
        issues.push('Image file too large. Please use under 10MB');
      }

      if (file.size < 50 * 1024) {
        issues.push('Image quality may be too low');
      }

      resolve({
        valid: issues.length === 0,
        issues,
        dimensions: `${img.width}x${img.height}`,
        size: (file.size / 1024 / 1024).toFixed(2) + 'MB'
      });
    };
    img.onerror = () => {
      URL.revokeObjectURL(objectUrl); // Fix #1: revoke on error too
      resolve({
        valid: false,
        issues: ['Failed to load image'],
        dimensions: 'Unknown',
        size: 'Unknown'
      });
    };
    img.src = objectUrl;
  });
};

// Camera
const startCamera = async () => {
  try {
    uploadedImage.value = null;
    selectedFile.value = null;
    hasPredicted.value = false;
    stream = await navigator.mediaDevices.getUserMedia({
      video: {
        facingMode: currentFacingMode.value,
        width: { ideal: 1920 },
        height: { ideal: 1080 }
      },
    });
    if (videoRef.value) videoRef.value.srcObject = stream;
    isCameraOn.value = true;
    startCameraHint();

    // Detect if device has multiple cameras
    const devices = await navigator.mediaDevices.enumerateDevices();
    const videoInputs = devices.filter(d => d.kind === "videoinput");
    hasMultipleCameras.value = videoInputs.length > 1;
  } catch (e) {
    console.error("Camera error:", e);
    errorMessage.value = 'Camera access denied. Please enable camera permissions.';
    showError.value = true;
    setTimeout(() => showError.value = false, 5000);
  }
};

const flipCamera = async () => {
  currentFacingMode.value = currentFacingMode.value === "environment" ? "user" : "environment";
  // Stop existing stream
  if (stream) {
    stream.getTracks().forEach((t) => t.stop());
    stream = null;
  }
  isFlashOn.value = false;
  stopCameraHint();
  try {
    stream = await navigator.mediaDevices.getUserMedia({
      video: {
        facingMode: currentFacingMode.value,
        width: { ideal: 1920 },
        height: { ideal: 1080 }
      },
    });
    if (videoRef.value) videoRef.value.srcObject = stream;
    startCameraHint();
  } catch (e) {
    console.error("Flip camera error:", e);
    isCameraOn.value = false; // Fix #10: mark camera as off so UI doesn't get stuck
    errorMessage.value = 'Could not switch camera.';
    showError.value = true;
    setTimeout(() => showError.value = false, 5000);
  }
};

const stopCamera = () => {
  if (stream) {
    stream.getTracks().forEach((t) => t.stop());
    stream = null;
  }
  if (videoRef.value) videoRef.value.srcObject = null;
  isCameraOn.value = false;
  stopCameraHint();
  if (!selectedFile.value) {
    uploadedImage.value = null;
  }
};

// Floating Camera Hint Logic (temporarily disabled)
const startCameraHint = () => {
  // Uncomment below to re-enable camera hints
  /*
  stopCameraHint();
  const canvas = document.createElement("canvas");
  const ctx = canvas.getContext("2d");

  hintInterval = setInterval(() => {
    if (!videoRef.value || videoRef.value.readyState < 2) return;
    const w = videoRef.value.videoWidth;
    const h = videoRef.value.videoHeight;
    if (!w || !h) return;

    canvas.width = w;
    canvas.height = h;
    ctx.drawImage(videoRef.value, 0, 0, w, h);
    const frame = ctx.getImageData(0, 0, w, h);
    const data = frame.data;

    let brightness = 0;
    let skinCount = 0;

    for (let i = 0; i < data.length; i += 4) {
      const r = data[i];
      const g = data[i + 1];
      const b = data[i + 2];
      const gray = (r + g + b) / 3;
      brightness += gray;
      const isSkin =
        r > 90 &&
        g > 40 &&
        b > 20 &&
        r > b &&
        r - g > 15 &&
        !(r > 230 && g > 230 && b > 230);
      if (isSkin) skinCount++;
    }

    const mean = brightness / (data.length / 4);
    const skinRatio = (skinCount / (data.length / 4)) * 100;
    let sumSq = 0;
    for (let i = 0; i < data.length; i += 4) {
      const gray = (data[i] + data[i + 1] + data[i + 2]) / 3;
      sumSq += (gray - mean) ** 2;
    }
    const contrast = Math.sqrt(sumSq / (data.length / 4));

    if (mean < 60) {
      cameraHint.value = "Too dark. Move to better lighting.";
      hintColor.value = "bg-red-600/80";
    } else if (mean > 200) {
      cameraHint.value = "Too bright. Reduce glare or light.";
      hintColor.value = "bg-yellow-500/80";
    } else if (contrast < 20) {
      cameraHint.value = "Blurry image. Hold steady and refocus.";
      hintColor.value = "bg-red-600/80";
    } else if (skinRatio < 60) {
      cameraHint.value = "Too far. Move closer until skin fills view.";
      hintColor.value = "bg-yellow-500/80";
    } else if (skinRatio > 99) {
      cameraHint.value = "Too close. Move camera back slightly.";
      hintColor.value = "bg-yellow-500/80";
    } else {
      cameraHint.value = "";  // No text when perfect
      hintColor.value = "bg-green-600/80";
    }
  }, 100);
  */
};

const stopCameraHint = () => {
  if (hintInterval) clearInterval(hintInterval);
  hintInterval = null;
  cameraHint.value = "";
  hintColor.value = "bg-gray-700";
};

const captureFrame = () => {
  if (!videoRef.value) return null;
  const video = videoRef.value;
  const videoW = video.videoWidth || 640;
  const videoH = video.videoHeight || 480;

  // Match the preview box aspect ratio (full width : 240px height)
  const previewEl = video.parentElement;
  const boxW = previewEl ? previewEl.clientWidth : 480;
  const boxH = previewEl ? previewEl.clientHeight : 240;
  const boxAspect = boxW / boxH;
  const videoAspect = videoW / videoH;

  let srcX = 0, srcY = 0, srcW = videoW, srcH = videoH;
  if (videoAspect > boxAspect) {
    // Video is wider than box — crop sides
    srcH = videoH;
    srcW = videoH * boxAspect;
    srcX = (videoW - srcW) / 2;
  } else {
    // Video is taller than box — crop top/bottom
    srcW = videoW;
    srcH = videoW / boxAspect;
    srcY = (videoH - srcH) / 2;
  }

  const canvas = document.createElement("canvas");
  canvas.width = Math.round(srcW);
  canvas.height = Math.round(srcH);
  const ctx = canvas.getContext("2d");
  ctx.drawImage(video, srcX, srcY, srcW, srcH, 0, 0, canvas.width, canvas.height);

  return new Promise((resolve) => {
    canvas.toBlob((blob) => {
      if (blob) {
        const file = new File([blob], "camera_snapshot.png", { type: "image/png" });
        resolve(file);
      } else resolve(null);
    }, "image/png");
  });
};

// Upload + Cropper
const handleFileUpload = async (event) => {
  const file = event.target.files?.[0];
  if (!file) return;
  stopCamera();
  hasPredicted.value = false;

  if (cropperInstance) {
    cropperInstance.destroy();
    cropperInstance = null;
  }
  if (tempImage.value) {
    URL.revokeObjectURL(tempImage.value);
    tempImage.value = null;
  }

  tempImage.value = URL.createObjectURL(file);
  showCropper.value = true;
  document.body.style.overflow = "hidden";
  await nextTick();
  initCropper();
};

const initCropper = () => {
  const img = document.getElementById("cropperImage");
  if (!img) return;
  if (cropperInstance) cropperInstance.destroy();
  cropperInstance = new Cropper(img, {
    aspectRatio: 1,
    viewMode: 1,
    autoCropArea: 1,
    responsive: true,
    movable: true,
    zoomable: true,
    background: true,
  });
};

const confirmCrop = () => {
  if (!cropperInstance) return;
  const canvas = cropperInstance.getCroppedCanvas({
    maxWidth: 800,
    maxHeight: 800,
  });

  // Fix #2: destroy cropper and close modal only AFTER blob is ready
  canvas.toBlob((blob) => {
    if (blob) {
      selectedFile.value = new File([blob], "cropped.png", {
        type: "image/png",
      });
      uploadedImage.value = URL.createObjectURL(blob);
    }

    if (cropperInstance) {
      cropperInstance.destroy();
      cropperInstance = null;
    }
    showCropper.value = false;
    document.body.style.overflow = "";

    if (tempImage.value) {
      URL.revokeObjectURL(tempImage.value);
      tempImage.value = null;
    }
    if (fileInputRef.value) fileInputRef.value.value = "";
  }, "image/png");
};

const cancelCrop = () => {
  if (cropperInstance) {
    cropperInstance.destroy();
    cropperInstance = null;
  }
  showCropper.value = false;
  document.body.style.overflow = "";
  if (tempImage.value) {
    URL.revokeObjectURL(tempImage.value);
    tempImage.value = null;
  }
  if (fileInputRef.value) fileInputRef.value.value = "";
};

// ============================================================
// FIX: waitForSession — polls until Supabase session is stable
// Solves the Google OAuth double-fire race condition where the
// session isn't ready on first SIGNED_IN event.
// ============================================================
const waitForSession = async (maxWait = 4000) => {
  // Fast path — session already exists
  const { data: { session } } = await supabase.auth.getSession();
  if (session) return session;

  // Slow path — poll every 250ms until session settles (Google OAuth)
  return new Promise((resolve) => {
    const start = Date.now();
    const interval = setInterval(async () => {
      const { data: { session } } = await supabase.auth.getSession();
      if (session || Date.now() - start > maxWait) {
        clearInterval(interval);
        resolve(session ?? null);
      }
    }, 250);
  });
};

// Predict + Save
const canPredict = computed(() => {
  return (isCameraOn.value || uploadedImage.value !== null) && !isLoading.value && !hasPredicted.value;
});

const API_BASE_URL = (
  window?.process?.type === 'renderer' ||
  navigator.userAgent.includes('Electron') ||
  window.location.protocol === 'file:'
)
  ? 'http://127.0.0.1:8000'
  : import.meta.env.VITE_API_BASE_URL;

// Step 1: capture frame from camera and show preview
const takePhoto = async () => {
  const fileToSend = await captureFrame();
  if (!fileToSend) return;
  selectedFile.value = fileToSend;
  uploadedImage.value = URL.createObjectURL(fileToSend);
  stopCamera();
  photoCaptured.value = true;
};

// Step 2: run the actual prediction
const sendToBackend = async () => {
  // If camera is on and no photo taken yet, just capture first
  if (isCameraOn.value) {
    await takePhoto();
    return;
  }

  const fileToSend = selectedFile.value;
  if (!fileToSend) return;

  const validation = await validateImage(fileToSend);
  if (!validation.valid) {
    errorMessage.value = 'Image Quality Issues:\n' + validation.issues.join('\n');
    showError.value = true;
    setTimeout(() => showError.value = false, 5000);
    return;
  }

  // ✅ FIX: Wait for a valid session before hitting the backend.
  // Google OAuth fires onAuthStateChange twice; the first event arrives
  // before the session is fully committed, causing the predict call to
  // fail. Polling getSession() ensures we have a stable token.
  const session = await waitForSession();
  if (!session) {
    errorMessage.value = 'Your session is not ready yet. Please try again or re-login.';
    showError.value = true;
    setTimeout(() => showError.value = false, 5000);
    return;
  }

  const formData = new FormData();
  formData.append("file", fileToSend);

  try {
    isLoading.value = true;
    showResults.value = false;

    // Fix #6: progress now reflects real stages, not arbitrary timeouts
    loadingStage.value = 'Uploading image...';
    loadingProgress.value = 20;

    const apiStart = Date.now();
    const res = await axios.post(`${API_BASE_URL}/predict`, formData, {
      headers: {
        "Content-Type": "multipart/form-data",
        // ✅ FIX: Attach the Bearer token so the backend can authenticate
        // the request. Without this, Google OAuth users get 401/connection
        // refused on the very first predict attempt.
        "Authorization": `Bearer ${session.access_token}`,
      },
      timeout: 60000,
      onUploadProgress: (e) => {
        if (e.total) {
          // Scale upload progress to 20–50% of the bar
          loadingProgress.value = 20 + Math.round((e.loaded / e.total) * 30);
          loadingStage.value = 'Uploading image...';
        }
      },
    });

    loadingStage.value = 'Analyzing patterns...';
    loadingProgress.value = 75;

    predictionDuration.value = ((Date.now() - apiStart) / 1000).toFixed(2);

    if (res.data.success === false) {
      isLoading.value = false;
      errorMessage.value = res.data.message || "No results detected.";
      showError.value = true;
      setTimeout(() => showError.value = false, 5000);
      return;
    }
    predictions.value = res.data;

    loadingStage.value = 'Finalizing results...';
    loadingProgress.value = 90;

    setTimeout(async () => {
      isLoading.value = false;
      showResults.value = true;
      loadingProgress.value = 100;
      photoCaptured.value = false;
      hasPredicted.value = true;
      await nextTick();
      (top1Ref.value || resultsRef.value)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 1000);

    // ✅ FIX: Use session.user directly instead of a second getUser() call.
    // This avoids an extra async round-trip that could also race on
    // Google OAuth, and session.user is already available from above.
    const user = session.user;
    if (!user) {
      console.error("User not found in session!");
      return;
    }
    const filePath = `${user.id}/${Date.now()}_${fileToSend.name}`;
    const { error: storageError } = await supabase.storage
      .from("user-images")
      .upload(filePath, fileToSend);
    if (storageError) {
      console.error("Storage upload error:", storageError.message);
      // Fix #9: notify user that saving to gallery failed
      errorMessage.value = 'Result shown but could not save to gallery: ' + storageError.message;
      showError.value = true;
      setTimeout(() => showError.value = false, 6000);
      return;
    }
    const { error: insertError } = await supabase.from("images").insert({
      user_id: user.id,
      file_path: filePath,
      prediction: predictions.value,
    });
    if (insertError) {
      console.error("DB insert error:", insertError.message);
      errorMessage.value = 'Result shown but could not save to gallery: ' + insertError.message;
      showError.value = true;
      setTimeout(() => showError.value = false, 6000);
    }
  } catch (err) {
    console.error("Backend or Supabase error:", err);
    predictions.value = null;
    isLoading.value = false;

    errorMessage.value = '';

    if (!navigator.onLine) {
      errorMessage.value = 'No internet connection. Please check your network.';
    } else if (err.response?.status === 413) {
      errorMessage.value = 'Image file is too large. Please use a smaller image.';
    } else if (err.response?.status === 500) {
      errorMessage.value = 'Server error. Please try again in a moment.';
    } else if (err.code === 'ECONNABORTED') {
      errorMessage.value = 'Request timeout. Please try again with a smaller image.';
    } else {
      errorMessage.value = 'Analysis failed. Please try again or contact support.';
    }

    showError.value = true;
    setTimeout(() => showError.value = false, 5000);
  }
};

// Flash functionality
const hasFlash = ref(false);
const isFlashOn = ref(false);

const checkFlashAvailability = async () => {
  try {
    const constraints = {
      video: {
        facingMode: "environment",
        width: { ideal: 1920 },
        height: { ideal: 1080 }
      }
    };

    const testStream = await navigator.mediaDevices.getUserMedia(constraints);
    const tracks = testStream.getTracks();
    hasFlash.value = tracks.some(track => track.getCapabilities().torch !== undefined);
    tracks.forEach(track => track.stop());
  } catch (error) {
    console.error("Error checking flash availability:", error);
    hasFlash.value = false;
  }
};

const toggleFlash = async () => {
  if (!stream || !hasFlash.value) return;

  try {
    const track = stream.getVideoTracks()[0];
    if (track.getCapabilities().torch !== undefined) {
      isFlashOn.value = !isFlashOn.value;
      await track.applyConstraints({
        advanced: [{
          torch: isFlashOn.value
        }]
      });
    }
  } catch (error) {
    console.error("Error toggling flash:", error);
    errorMessage.value = 'Failed to toggle flash. Please try again.';
    showError.value = true;
    setTimeout(() => showError.value = false, 5000);
  }
};

// Retake Photo
const retakePhoto = async () => {
  uploadedImage.value = null;
  selectedFile.value = null;
  predictions.value = null;
  showResults.value = false;
  predictionDuration.value = null;
  isFlashOn.value = false;
  photoCaptured.value = false;
  hasPredicted.value = false;
  await startCamera();
};

// Disease Details functions
function openDetails(diseaseLabel) {
  const match = skinConditions.value.find(
    (d) => d.name.toLowerCase() === diseaseLabel.toLowerCase()
  );

  if (match) {
    selectedDisease.value = match;
  } else {
    console.warn("No match found for:", diseaseLabel);
  }
}

function closeDetails() {
  selectedDisease.value = null;
}

// Fix #8: handle broken disease modal image gracefully
function handleImageError(event) {
  event.target.style.display = 'none';
}

// Print functions
const confirmPrintResults = () => {
  showPrintConfirm.value = true;
};

const printResults = () => {
  showPrintConfirm.value = false;

  if (!predictions.value) {
    errorMessage.value = 'No results available to print!';
    showError.value = true;
    setTimeout(() => showError.value = false, 5000);
    return;
  }

  const pdf = new jsPDF({
    orientation: "portrait",
    unit: "mm",
    format: "a4",
  });

  let y = 20;

  const logo = new Image();
  logo.src = logoSrc;

  logo.onload = () => {
    const logoWidth = 55;
    const logoHeight = 25;
    const logoX = 20;
    const logoY = y - 8;

    pdf.addImage(logo, "PNG", logoX, logoY, logoWidth, logoHeight);

    pdf.setFont("helvetica", "bold");
    pdf.setTextColor(0, 51, 153);
    pdf.setFontSize(18);

    const title = "DermAI Results & Analysis";
    const pageWidth = pdf.internal.pageSize.getWidth();
    const textWidth = pdf.getTextWidth(title);
    const titleX = pageWidth - textWidth - 20;

    pdf.text(title, titleX, y);

    y += 10;

    pdf.setFont("helvetica", "normal");
    pdf.setFontSize(12);
    pdf.setTextColor(0, 0, 0);

    const date = new Date().toLocaleString('en-PH', { timeZone: 'Asia/Manila' }); // Fix #7: explicit timezone
    const dateWidth = pdf.getTextWidth(`Generated on: ${date}`);
    const dateX = pageWidth - dateWidth - 20;

    pdf.text(`Generated on: ${date}`, dateX, y);
    y += 10;

    pdf.setDrawColor(100, 149, 237);
    pdf.line(20, y, 190, y);
    y += 10;

    pdf.setFont("helvetica", "italic");
    pdf.text("Model: YOLO + EfficientNet Fusion (Top 3 Predictions)", 20, y);
    y += 12;

    if (uploadedImage.value) {
      try {
        const img = new Image();
        img.src = uploadedImage.value;
        img.onload = () => {
          const imgWidth = 90;
          const imgHeight = 90;
          const x = (210 - imgWidth) / 2;
          pdf.addImage(img, "PNG", x, y, imgWidth, imgHeight);
          y += imgHeight + 10;
          addResultsSection(pdf, y);
        };
        return;
      } catch (error) {
        console.error("Image failed to load:", error);
        addResultsSection(pdf, y);
      }
    } else {
      addResultsSection(pdf, y);
    }
  };

  function addResultsSection(pdf, yStart) {
    let y = yStart;

    pdf.setFont("helvetica", "bold");
    pdf.setTextColor(0, 51, 153);
    pdf.text("Top Predictions:", 20, y);
    y += 8;

    pdf.setFont("helvetica", "bold");
    pdf.setTextColor(0, 51, 153);
    pdf.text(`TOP 1: ${predictions.value.top1.fused.label}`, 25, y);
    y += 6;

    pdf.setFont("helvetica", "bold");
    pdf.setTextColor(26, 43, 255);
    pdf.text(
      `Fused: ${predictions.value.top1.fused.label} (${(
        predictions.value.top1.fused.confidence * 100
      ).toFixed(1)}%)`,
      30,
      y
    );
    y += 6;
    pdf.setTextColor(0, 0, 0);
    pdf.setFont("helvetica", "normal");
    pdf.text(
      `EffNet: ${predictions.value.top1.effnet.label} (${(
        predictions.value.top1.effnet.confidence * 100
      ).toFixed(1)}%)`,
      30,
      y
    );
    y += 6;
    pdf.setTextColor(0, 0, 0);
    pdf.setFont("helvetica", "normal");
    pdf.text(
      `YOLO: ${predictions.value.top1.yolo.label} (${(
        predictions.value.top1.yolo.confidence * 100
      ).toFixed(1)}%)`,
      30,
      y
    );
    y += 10;

    if (predictions.value.top2) {
      pdf.setFont("helvetica", "bold");
      pdf.setTextColor(0, 51, 153);
      pdf.text(`TOP 2: ${predictions.value.top2.label}`, 25, y);
      y += 6;
      pdf.setFont("helvetica", "normal");
      pdf.setTextColor(0, 0, 0);
      pdf.text(
        `Confidence: ${(predictions.value.top2.confidence * 100).toFixed(1)}%`,
        30,
        y
      );
      y += 10;
    }

    if (predictions.value.top3) {
      pdf.setFont("helvetica", "bold");
      pdf.setTextColor(0, 51, 153);
      pdf.text(`TOP 3: ${predictions.value.top3.label}`, 25, y);
      y += 6;
      pdf.setFont("helvetica", "normal");
      pdf.setTextColor(0, 0, 0);
      pdf.text(
        `Confidence: ${(predictions.value.top3.confidence * 100).toFixed(1)}%`,
        30,
        y
      );
      y += 10;
    }

    pdf.setDrawColor(200, 200, 200);
    pdf.line(20, y, 190, y);
    y += 10;
    pdf.setFont("helvetica", "italic");
    pdf.setTextColor(150, 0, 0);
    pdf.text(
      "Disclaimer: Derm-AI assists in identifying possible skin conditions but is not a substitute for medical advice.",
      20,
      y,
      { maxWidth: 170 }
    );

    pdf.save(`DermAI_Results_${Date.now()}.pdf`);
  }
};

// Lifecycle hooks
onMounted(async () => {
  setTimeout(() => (showCard.value = true), 300);
  checkFlashAvailability();
  checkTNCAcceptance();
  applyResponsiveScroll();
  window.addEventListener('resize', handleResize);
  window.addEventListener('keydown', handleEscapeKey);

  // Fix #3: merged second onMounted — load skin conditions data
  try {
    const res = await fetch("./data.json");
    const data = await res.json();
    skinConditions.value = data.skinConditions;
    console.log("✅ Skin conditions loaded:", skinConditions.value);
  } catch (err) {
    console.error("Error loading JSON:", err);
  }
});

onBeforeUnmount(() => {
  stopCamera();
  stopCameraHint();
  if (cropperInstance) cropperInstance.destroy();
  document.body.style.overflow = "";
  window.removeEventListener('resize', handleResize);
  window.removeEventListener('keydown', handleEscapeKey);
});

watch(showCropper, () => applyResponsiveScroll());
</script>

<template>
  <!-- Terms & Conditions Overlay -->
  <transition name="fade">
    <div v-if="showPrivacyNotice" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center">
      <div class="bg-white rounded-2xl shadow-2xl p-6 w-[90%] max-w-md border border-gray-200">
        <h2 class="text-2xl font-bold text-center mb-4 text-blue-700">
          Terms & Conditions
        </h2>
        <div class="text-gray-600 mb-6">
          <p class="mb-4">
            By using Derm-AI, you acknowledge that this application is for educational and awareness purposes only.
            It is not a replacement for professional medical diagnosis or treatment.
          </p>
          <p>
            Please consult a qualified healthcare professional for proper diagnosis and treatment.
          </p>
        </div>
        <div class="flex justify-end space-x-4">
          <button @click="onDeclined" class="px-4 py-2 bg-red-500 text-white rounded-lg hover:bg-red-600 transition">
            Decline
          </button>
          <button @click="onAccepted" class="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition">
            Accept
          </button>
        </div>
      </div>
    </div>
  </transition>

  <!-- DermAI Scan Page -->
  <div
    class="relative flex items-center justify-center min-h-screen bg-gradient-to-b from-white to-blue-50 overflow-hidden px-4 sm:px-6 py-10 transition-colors duration-300">
    <!-- Background Blur Circles -->
    <div class="absolute top-10 left-10 w-40 h-40 bg-blue-200/30 rounded-full blur-3xl"></div>
    <div class="absolute bottom-12 right-12 w-48 h-48 bg-blue-300/20 rounded-full blur-3xl"></div>

    <!-- Error Toast -->
    <transition name="fade">
      <div v-if="showError"
        class="fixed top-4 right-4 bg-red-500 text-white px-6 py-4 rounded-lg shadow-lg z-50 max-w-md">
        <div class="flex items-start space-x-3">
          <svg class="w-6 h-6 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
            <path fill-rule="evenodd"
              d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" />
          </svg>
          <div>
            <p class="font-semibold">Error</p>
            <p class="text-sm whitespace-pre-line">{{ errorMessage }}</p>
          </div>
        </div>
      </div>
    </transition>

    <!-- Desktop Help Tooltips (Fixed Position) -->
    <div v-if="!isMobile && !showCropper && !showPrivacyNotice" class="fixed top-24 right-6 z-40 flex flex-col gap-4">
      <!-- How to Use Tooltip -->
      <div class="relative group">
        <button
          class="w-12 h-12 bg-gradient-to-r from-blue-600 to-blue-400 text-white rounded-2xl shadow-lg flex items-center justify-center hover:scale-110 hover:shadow-blue-400/50 transition-all duration-300"
          aria-label="How to Use">
          <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M13 16h-1v-4h-1m1-4h.01M12 9h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
        </button>

        <!-- Tooltip Content -->
        <div
          class="absolute right-14 top-0 w-80 bg-white text-gray-800 border border-gray-200 rounded-2xl shadow-2xl p-5 opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-300 z-50">
          <h3 class="text-blue-600 font-bold text-lg mb-3 flex items-center gap-2">
            <svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
              <path
                d="M11 3a1 1 0 10-2 0v1a1 1 0 102 0V3zM15.657 5.757a1 1 0 00-1.414-1.414l-.707.707a1 1 0 001.414 1.414l.707-.707zM18 10a1 1 0 01-1 1h-1a1 1 0 110-2h1a1 1 0 011 1zM5.05 6.464A1 1 0 106.464 5.05l-.707-.707a1 1 0 00-1.414 1.414l.707.707zM5 10a1 1 0 01-1 1H3a1 1 0 110-2h1a1 1 0 011 1zM8 16v-1h4v1a2 2 0 11-4 0zM12 14c.015-.34.208-.646.477-.859a4 4 0 10-4.954 0c.27.213.462.519.476.859h4.002z" />
            </svg>
            How to Use Derm-AI
          </h3>
          <div class="space-y-2 text-sm leading-relaxed text-gray-700">
            <p><span class="font-semibold text-blue-600">1.</span> Click <strong>Start Camera</strong> to capture your
              skin in real-time</p>
            <p><span class="font-semibold text-blue-600">2.</span> Or click <strong>Choose File</strong> to upload an
              existing image</p>
            <p><span class="font-semibold text-blue-600">3.</span> Then click <strong>Predict Image</strong> to analyze
              your results</p>
            <div class="mt-3 pt-3 border-t border-blue-100">
              <p class="text-xs text-blue-800 flex items-start gap-2">
                <svg class="w-4 h-4 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                  <path
                    d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                </svg>
                <span><strong>Tip:</strong> Use clear, well-lit photos with good focus for best accuracy</span>
              </p>
            </div>
          </div>
        </div>
      </div>

      <!-- Disclaimer Tooltip -->
      <div class="relative group">
        <button
          class="w-12 h-12 bg-gradient-to-r from-red-500 to-red-600 text-white rounded-2xl shadow-lg flex items-center justify-center hover:scale-110 hover:shadow-red-400/50 transition-all duration-300"
          aria-label="Important Notice">
          <svg xmlns="http://www.w3.org/2000/svg" fill="currentColor" viewBox="0 0 24 24" class="h-6 w-6"
            stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
        </button>

        <!-- Tooltip Content -->
        <div
          class="absolute right-14 top-0 w-96 bg-white text-gray-800 border border-gray-200 rounded-2xl shadow-2xl p-5 opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-300 z-50">
          <h3 class="text-red-600 font-bold text-lg mb-3 flex items-center gap-2">
            <svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd"
                d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
                clip-rule="evenodd" />
            </svg>
            Important Notice
          </h3>
          <div class="space-y-3 text-sm leading-relaxed text-gray-700">
            <p>
              Derm-AI is for <strong>educational and awareness purposes only</strong>. It is <strong>not a
                replacement</strong> for diagnosis or treatment by a licensed dermatologist.
            </p>
            <div class="pt-3 border-t border-red-100">
              <p class="text-xs text-red-800 flex items-start gap-2">
                <svg class="w-4 h-4 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd"
                    d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z"
                    clip-rule="evenodd" />
                </svg>
                <span><strong>Always consult a healthcare professional</strong> for proper medical diagnosis and
                  treatment</span>
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Mobile Info Button (Bottom Right FAB) -->
    <button v-if="isMobile && !showCropper && !showPrivacyNotice" @click="showMobileInfo = true"
      class="fixed bottom-6 right-6 w-14 h-14 bg-gradient-to-r from-blue-600 to-blue-400 text-white rounded-full shadow-lg flex items-center justify-center hover:scale-110 active:scale-95 transition-all duration-300 z-20"
      aria-label="Show help information">
      <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
          d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
      </svg>
    </button>

    <!-- Mobile Info Panel -->
    <transition name="slide-up">
      <div v-if="showMobileInfo && isMobile" class="fixed inset-0 z-50 flex items-end"
        @click.self="showMobileInfo = false">
        <div class="absolute inset-0 bg-black/50 backdrop-blur-sm" @click="showMobileInfo = false"></div>

        <div class="relative w-full bg-white rounded-t-3xl shadow-2xl max-h-[85vh] overflow-hidden flex flex-col">
          <!-- Handle Bar -->
          <div class="flex justify-center pt-3 pb-2 cursor-pointer" @click="showMobileInfo = false">
            <div class="w-12 h-1.5 bg-gray-300 rounded-full"></div>
          </div>

          <!-- Header with Close Button -->
          <div class="flex items-center justify-between px-6 pb-3 border-b border-gray-100">
            <h2 class="text-lg font-bold text-gray-800">Help & Information</h2>
            <button @click="showMobileInfo = false"
              class="w-8 h-8 flex items-center justify-center text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-full transition"
              aria-label="Close information panel">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>

          <!-- Scrollable Content -->
          <div class="flex-1 overflow-y-auto px-6 py-6 space-y-6">
            <!-- How to Use Section -->
            <div class="space-y-3">
              <div class="flex items-center space-x-3">
                <div
                  class="w-10 h-10 bg-gradient-to-r from-blue-600 to-blue-400 text-white rounded-xl flex items-center justify-center flex-shrink-0 shadow-md">
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                      d="M13 16h-1v-4h-1m1-4h.01M12 9h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                </div>
                <h3 class="text-lg font-bold text-blue-700">How to Use Derm-AI</h3>
              </div>
              <div class="bg-blue-50 rounded-xl p-4 space-y-3">
                <div class="flex items-start space-x-3">
                  <span
                    class="flex-shrink-0 w-6 h-6 bg-blue-600 text-white rounded-full flex items-center justify-center text-sm font-bold">1</span>
                  <p class="text-gray-700 flex-1">Click <strong>Start Camera</strong> to capture your skin in real-time
                  </p>
                </div>
                <div class="flex items-start space-x-3">
                  <span
                    class="flex-shrink-0 w-6 h-6 bg-blue-600 text-white rounded-full flex items-center justify-center text-sm font-bold">2</span>
                  <p class="text-gray-700 flex-1">Or click <strong>Choose File</strong> to upload an existing image</p>
                </div>
                <div class="flex items-start space-x-3">
                  <span
                    class="flex-shrink-0 w-6 h-6 bg-blue-600 text-white rounded-full flex items-center justify-center text-sm font-bold">3</span>
                  <p class="text-gray-700 flex-1">Then click <strong>Predict Image</strong> to analyze your results</p>
                </div>
                <div class="mt-4 pt-3 border-t border-blue-200">
                  <p class="text-sm text-blue-800 flex items-start space-x-2">
                    <svg class="w-5 h-5 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                      <path
                        d="M11 3a1 1 0 10-2 0v1a1 1 0 102 0V3zM15.657 5.757a1 1 0 00-1.414-1.414l-.707.707a1 1 0 001.414 1.414l.707-.707zM18 10a1 1 0 01-1 1h-1a1 1 0 110-2h1a1 1 0 011 1zM5.05 6.464A1 1 0 106.464 5.05l-.707-.707a1 1 0 00-1.414 1.414l.707.707zM5 10a1 1 0 01-1 1H3a1 1 0 110-2h1a1 1 0 011 1zM8 16v-1h4v1a2 2 0 11-4 0zM12 14c.015-.34.208-.646.477-.859a4 4 0 10-4.954 0c.27.213.462.519.476.859h4.002z" />
                    </svg>
                    <span><strong>Tip:</strong> For best accuracy, use clear and well-lit photos with good focus on the
                      affected area</span>
                  </p>
                </div>
              </div>
            </div>

            <!-- Divider -->
            <div class="border-t border-gray-200"></div>

            <!-- Disclaimer Section -->
            <div class="space-y-3">
              <div class="flex items-center space-x-3">
                <div
                  class="w-10 h-10 bg-gradient-to-r from-red-500 to-red-600 text-white rounded-xl flex items-center justify-center flex-shrink-0 shadow-md">
                  <svg class="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                      d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                </div>
                <h3 class="text-lg font-bold text-red-600">Important Notice</h3>
              </div>
              <div class="bg-red-50 rounded-xl p-4 space-y-3">
                <p class="text-gray-700 leading-relaxed">
                  Derm-AI is for <strong>educational and awareness purposes only</strong>. It is <strong>not a
                    replacement</strong> for diagnosis or treatment by a licensed dermatologist.
                </p>
                <div class="pt-3 border-t border-red-200">
                  <p class="text-sm text-red-800 flex items-start space-x-2">
                    <svg class="w-5 h-5 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                      <path fill-rule="evenodd"
                        d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
                        clip-rule="evenodd" />
                    </svg>
                    <span><strong>Always consult a healthcare professional</strong> for proper medical diagnosis and
                      treatment advice</span>
                  </p>
                </div>
              </div>
            </div>

            <!-- Additional Tips Section -->
            <div class="space-y-3">
              <div class="flex items-center space-x-3">
                <div
                  class="w-10 h-10 bg-gradient-to-r from-green-500 to-green-600 text-white rounded-xl flex items-center justify-center flex-shrink-0 shadow-md">
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                      d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                </div>
                <h3 class="text-lg font-bold text-green-700">Best Practices</h3>
              </div>
              <div class="bg-green-50 rounded-xl p-4 space-y-2">
                <div class="flex items-start space-x-2 text-sm text-gray-700">
                  <span class="text-green-600 mt-1">✓</span>
                  <p>Ensure good lighting when taking photos</p>
                </div>
                <div class="flex items-start space-x-2 text-sm text-gray-700">
                  <span class="text-green-600 mt-1">✓</span>
                  <p>Keep the camera steady to avoid blurry images</p>
                </div>
                <div class="flex items-start space-x-2 text-sm text-gray-700">
                  <span class="text-green-600 mt-1">✓</span>
                  <p>Fill the frame with the affected skin area</p>
                </div>
                <div class="flex items-start space-x-2 text-sm text-gray-700">
                  <span class="text-green-600 mt-1">✓</span>
                  <p>Avoid shadows or glare on the skin</p>
                </div>
                <div class="flex items-start space-x-2 text-sm text-gray-700">
                  <span class="text-green-600 mt-1">✓</span>
                  <p>Use images with at least 300x300px resolution</p>
                </div>
              </div>
            </div>
          </div>

          <!-- Footer CTA -->
          <div class="border-t border-gray-100 px-6 py-4 bg-gray-50">
            <button @click="showMobileInfo = false"
              class="w-full py-3 bg-gradient-to-r from-blue-600 to-blue-400 text-white font-semibold rounded-xl shadow-md hover:shadow-lg active:scale-98 transition">
              Got it, let's start!
            </button>
          </div>
        </div>
      </div>
    </transition>

    <!-- Main Content -->
    <div class="w-full flex flex-col items-center pt-20 lg:pt-0 z-5 overflow-hidden">
      <div
        class="relative w-full max-w-[1300px] mx-auto flex flex-col lg:flex-row items-stretch justify-center gap-8 transition duration-300"
        :class="{ 'blur-sm opacity-70': showCropper }">

        <!-- Scanner Card -->
        <transition name="fade-slide" appear>
          <div v-if="showCard" class="relative shrink-0 w-full sm:w-[480px] bg-white
              rounded-2xl shadow-xl border border-blue-100
              p-6 sm:p-8 flex flex-col items-center space-y-5 transition self-start">
            <!-- Logo -->
            <div class="flex items-center space-x-1 mb-0.5">
              <span class="text-3xl sm:text-4xl font-extrabold text-blue-700 border-b-4 border-blue-700 pr-1">
                Derm
              </span>
              <span class="text-3xl sm:text-4xl font-extrabold text-gray-800">
                AI
              </span>
            </div>

            <!-- Title -->
            <div class="text-center space-y-1">
              <h2 class="text-lg sm:text-2xl font-extrabold text-blue-700">
                AI-Powered Skin Analysis
              </h2>
              <p class="text-sm sm:text-base text-gray-600">
                Use your camera or upload a photo to begin
              </p>
            </div>

            <!-- Camera & Upload Buttons -->
            <div class="flex flex-row flex-wrap justify-center items-center gap-4 w-full">
              <!-- Start/Stop/Retake Camera -->
              <button @click="photoCaptured ? retakePhoto() : isCameraOn ? stopCamera() : startCamera()" :disabled="isLoading" :class="[
                'w-full sm:w-[48%] py-2.5 rounded-full font-semibold shadow-lg flex items-center justify-center space-x-2 text-sm sm:text-base transition-all duration-300',
                isLoading
                  ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                  : photoCaptured
                    ? 'bg-gradient-to-r from-orange-500 to-orange-400 text-white hover:scale-105 hover:shadow-orange-400/50'
                    : isCameraOn
                      ? 'bg-gradient-to-r from-red-500 to-red-600 text-white hover:scale-105 hover:shadow-red-400/50'
                      : 'bg-gradient-to-r from-blue-600 to-blue-400 text-white hover:scale-105 hover:shadow-blue-400/50',
              ]">
                <svg v-if="photoCaptured" xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                </svg>
                <svg v-else-if="!isCameraOn" xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none"
                  viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M3 7h2l2-3h10l2 3h2a1 1 0 011 1v11a1 1 0 01-1 1H3a1 1 0 01-1-1V8a1 1 0 011-1z" />
                  <circle cx="12" cy="13" r="4" stroke-width="2" />
                </svg>
                <svg v-else xmlns="http://www.w3.org/2000/svg" fill="currentColor" viewBox="0 0 24 24" class="h-4 w-4">
                  <rect x="6" y="6" width="12" height="12" rx="2" />
                </svg>
                <span>{{ photoCaptured ? "Retake Photo" : isCameraOn ? "Stop Camera" : "Start Camera" }}</span>
              </button>

              <!-- Upload Button -->
              <label for="fileInput" :class="[
                'w-full sm:w-[48%] py-2.5 rounded-full font-semibold shadow-lg flex items-center justify-center space-x-2 text-sm sm:text-base transition-all duration-300 cursor-pointer',
                isLoading
                  ? 'bg-gray-300 text-gray-400 cursor-not-allowed'
                  : 'bg-gradient-to-r from-blue-600 to-blue-400 text-white hover:scale-105 hover:shadow-blue-400/50',
              ]">
                <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24"
                  stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M4 16v2a2 2 0 002 2h12a2 2 0 002-2v-2M12 12V4m0 0l-4 4m4-4l4 4" />
                </svg>
                <span>Choose File</span>
              </label>
              <input ref="fileInputRef" type="file" id="fileInput" accept="image/*" class="hidden"
                @change="handleFileUpload" :disabled="isLoading" />
            </div>

            <!-- Camera or Image Preview -->
            <div class="relative w-full h-[240px] border-2 border-dashed border-blue-200
              rounded-2xl bg-blue-50
              flex items-center justify-center overflow-hidden shadow-inner">
              <video v-show="isCameraOn" ref="videoRef" autoplay playsinline muted
                class="w-full h-full object-cover rounded-2xl"></video>

              <!-- Floating Hint -->
              <div v-if="isCameraOn && cameraHint"
                class="absolute inset-0 flex items-center justify-center pointer-events-none">
                <div :class="[
                  'text-white px-4 py-2 rounded-full text-sm sm:text-base font-medium shadow-lg animate-pulse',
                  hintColor,
                ]">
                  {{ cameraHint }}
                </div>
              </div>

              <img v-if="uploadedImage && !isCameraOn" :src="uploadedImage" alt="Uploaded Preview"
                class="w-full h-full object-cover rounded-2xl" />

              <div v-show="!isCameraOn && !uploadedImage" class="text-gray-400 italic text-sm">
                📷 Ready
              </div>
              <button v-if="hasFlash && isCameraOn" @click="toggleFlash" :disabled="isLoading"
                class="absolute bottom-4 right-4 w-12 h-12 bg-white/90 backdrop-blur-sm text-gray-800 rounded-full shadow-lg flex items-center justify-center transition z-40 border-2"
                :class="[
                  isLoading
                    ? 'opacity-40 cursor-not-allowed border-gray-400'
                    : 'hover:scale-110 border-blue-500',
                  isFlashOn ? 'ring-4 ring-yellow-400' : ''
                ]">
                <svg v-if="!isFlashOn" class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
                <svg v-else class="w-6 h-6 text-yellow-500" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
              </button>

              <!-- Flip Camera Button (mobile only, shown when camera is on and multiple cameras exist) -->
              <button v-if="isMobile && isCameraOn && hasMultipleCameras" @click="flipCamera"
                class="absolute bottom-4 left-4 w-12 h-12 bg-white/90 backdrop-blur-sm text-gray-800 rounded-full shadow-lg flex items-center justify-center hover:scale-110 active:scale-95 transition z-40 border-2 border-blue-500"
                aria-label="Flip camera">
                <svg class="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                </svg>
              </button>
            </div>

            <!-- Predict / Take Photo Button -->
            <button @click="sendToBackend" :disabled="!canPredict || isLoading || hasPredicted" :class="[
              'w-full sm:w-2/3 py-2.5 rounded-full font-semibold shadow-lg flex items-center justify-center space-x-2 text-sm sm:text-base transition-all duration-300',
              hasPredicted
                ? 'bg-green-200 text-green-700 cursor-not-allowed'
                : !canPredict || isLoading
                  ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                  : 'bg-gradient-to-r from-blue-600 to-blue-400 text-white hover:scale-105 hover:shadow-blue-400/50',
            ]">
              <svg v-if="hasPredicted" xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
              </svg>
              <svg v-else-if="isCameraOn" xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M3 9a2 2 0 012-2h.93a2 2 0 001.664-.89l.812-1.22A2 2 0 0110.07 4h3.86a2 2 0 011.664.89l.812 1.22A2 2 0 0018.07 7H19a2 2 0 012 2v9a2 2 0 01-2 2H5a2 2 0 01-2-2V9z" />
                <circle cx="12" cy="13" r="3" stroke-width="2" />
              </svg>
              <svg v-else xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24"
                stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M13 16h-1v-4h-1m1-4h.01M12 9h.01M21 12c0 4.97-4.03 9-9 9s-9-4.03-9-9 4.03-9 9-9 9 4.03 9 9z" />
              </svg>
              <span>{{ isCameraOn ? "Take Photo" : hasPredicted ? "Prediction Complete" : "Predict Image" }}</span>
            </button>
          </div>
        </transition>

        <!-- Loading Section -->
        <transition name="fade-slide" appear>
          <div v-if="isLoading" class="relative w-full sm:w-[480px] bg-white rounded-2xl shadow-xl border border-blue-100/50
         p-6 sm:p-8 flex flex-col items-center justify-center space-y-6 transition">

            <div class="loader-dots mb-4"></div>
            <p class="text-blue-700 font-medium text-lg">{{ loadingStage }}</p>

            <!-- Progress Bar -->
            <div class="w-full max-w-md bg-gray-200 rounded-full h-3 overflow-hidden">
              <div
                class="bg-gradient-to-r from-blue-600 to-blue-400 h-3 rounded-full transition-all duration-500 ease-out"
                :style="{ width: loadingProgress + '%' }"></div>
            </div>

            <p class="text-sm text-gray-600">{{ loadingProgress }}% Complete</p>
          </div>
        </transition>

        <!-- Results Section -->
        <transition name="fade-slide" appear>
          <div v-if="showResults && predictions"
            ref="resultsRef"
            class="flex-[1.2] bg-white rounded-2xl shadow-xl border border-blue-100/50 flex flex-col justify-between p-5 sm:p-7 space-y-5 hover:shadow-2xl transition-all duration-300">
            <div class="flex items-start justify-between gap-3">
              <!-- Left: Title, Subtitle, and Prediction Time -->
              <div class="text-left space-y-1 min-w-0">
                <h2 class="text-lg sm:text-2xl font-extrabold text-blue-700">
                  Results & Analysis
                </h2>
                <p class="text-xs sm:text-sm text-gray-600">
                  YOLO + EfficientNet Fusion (Top 3)
                </p>
                <span v-if="predictionDuration"
                  class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-blue-50 border border-blue-200 text-xs text-blue-600 font-medium">
                  <svg xmlns="http://www.w3.org/2000/svg" class="h-3 w-3 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                      d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                  Prediction time: {{ predictionDuration }}s
                </span>
              </div>

              <!-- Right: Print Button -->
              <button @click="confirmPrintResults"
                class="flex-shrink-0 text-sm sm:text-base font-semibold text-white bg-blue-700 px-4 py-2 rounded-lg shadow hover:bg-blue-800 transition-all duration-200 whitespace-nowrap">
                Print Result
              </button>
            </div>

            <!-- Results Cards -->
            <div id="results-section" class="flex flex-col gap-5 flex-1">
              <!-- Top 1 Card -->
              <div ref="top1Ref"
                class="flex flex-col bg-white rounded-2xl shadow-xl border-4 border-blue-600 hover:shadow-2xl transition-all duration-300">

                <!-- Main Content Card -->
                <div class="p-4">
                  <!-- Header Inside -->
                  <div class="flex items-center justify-between mb-3 pb-3 border-b-2 border-blue-100">
                    <div class="flex items-center gap-2">
                      <div
                        class="w-10 h-10 rounded-xl bg-blue-600 flex items-center justify-center text-white font-bold text-lg shadow-lg">
                        1
                      </div>
                      <div class="text-lg font-bold text-blue-700">Highest Confidence</div>
                    </div>
                    <div class="px-3 py-1.5 bg-blue-600 text-white text-sm font-bold rounded-full shadow-lg">
                      {{ (predictions.top1.fused.confidence * 100).toFixed(1) }}%
                    </div>
                  </div>

                  <!-- Fused Result -->
                  <div class="mb-3">
                    <div class="text-xs font-bold text-blue-700 mb-1.5">Fused Model</div>
                    <div class="text-lg font-bold text-gray-900 mb-2">{{ predictions.top1.fused.label }}</div>
                    <div class="w-full bg-gray-200 rounded-full h-2.5 overflow-hidden shadow-inner">
                      <div
                        class="bg-gradient-to-r from-blue-600 via-blue-500 to-blue-400 h-2.5 rounded-full transition-all duration-700"
                        :style="{ width: (predictions.top1.fused.confidence * 100) + '%' }">
                      </div>
                    </div>
                  </div>

                  <!-- Supporting Models -->
                  <div class="space-y-2 pt-3 border-t border-gray-200">
                    <!-- YOLO Result -->
                    <div class="flex items-center justify-between">
                      <div class="flex-1">
                        <div class="text-xs font-semibold text-gray-600">YOLO: {{ predictions.top1.yolo.label }}</div>
                      </div>
                      <span class="text-xs font-semibold text-gray-700 ml-3">
                        {{ (predictions.top1.yolo.confidence * 100).toFixed(1) }}%
                      </span>
                    </div>

                    <!-- EffNet Result -->
                    <div class="flex items-center justify-between">
                      <div class="flex-1">
                        <div class="text-xs font-semibold text-gray-600">EfficientNet: {{ predictions.top1.effnet.label
                        }}</div>
                      </div>
                      <span class="text-xs font-semibold text-gray-700 ml-3">
                        {{ (predictions.top1.effnet.confidence * 100).toFixed(1) }}%
                      </span>
                    </div>
                  </div>
                </div>

                <!-- Footer Button -->
                <div class="mt-4 flex justify-end border-t border-blue-200 pt-2 pb-4 pr-5">
                  <button @click="openDetails(predictions.top1.fused.label)"
                    class="text-sm font-semibold text-blue-800 px-4 py-1.5 rounded-lg hover:bg-blue-700 hover:text-white transition-all duration-200">
                    View Details
                  </button>
                </div>
              </div>

              <!-- Top 2 Card -->
              <div v-if="predictions.top2"
                class="flex flex-col bg-white rounded-2xl shadow-lg border-3 border-blue-400 hover:shadow-xl transition-all duration-300">

                <div class="p-5">
                  <!-- Header Inside -->
                  <div class="flex items-center justify-between mb-4 pb-3 border-b border-blue-100">
                    <div class="flex items-center gap-3">
                      <div
                        class="w-10 h-10 rounded-lg bg-blue-400 flex items-center justify-center text-white font-bold text-lg shadow-md">
                        2
                      </div>
                      <div class="text-lg font-bold text-blue-700">Second Match</div>
                    </div>
                    <div class="px-3 py-1.5 bg-blue-400 text-white text-sm font-bold rounded-full">
                      {{ (predictions.top2.confidence * 100).toFixed(1) }}%
                    </div>
                  </div>

                  <!-- Disease Name -->
                  <div class="mb-4">
                    <div class="text-lg font-semibold text-gray-800 mb-3">{{ predictions.top2.label }}</div>
                    <div class="w-full bg-gray-200 rounded-full h-2.5 overflow-hidden">
                      <div
                        class="bg-gradient-to-r from-blue-400 to-blue-300 h-2.5 rounded-full transition-all duration-500"
                        :style="{ width: (predictions.top2.confidence * 100) + '%' }"></div>
                    </div>
                  </div>

                  <!-- Footer Button -->
                  <div class="mt-4 flex justify-end border-t border-blue-200 pt-2 ">
                    <button @click="openDetails(predictions.top2.label)"
                      class="text-sm font-semibold text-blue-800 px-4 py-1.5 rounded-lg hover:bg-blue-700 hover:text-white transition-all duration-200">
                      View Details
                    </button>
                  </div>
                </div>
              </div>

              <!-- Top 3 Card -->
              <div v-if="predictions.top3"
                class="flex flex-col bg-white rounded-2xl shadow-md border-2 border-blue-300 hover:shadow-lg transition-all duration-300">

                <div class="p-5">
                  <!-- Header Inside -->
                  <div class="flex items-center justify-between mb-4 pb-3 border-b border-blue-100">
                    <div class="flex items-center gap-3">
                      <div
                        class="w-9 h-9 rounded-lg bg-blue-300 flex items-center justify-center text-white font-bold shadow-sm">
                        3
                      </div>
                      <div class="text-base font-bold text-blue-600">Third Match</div>
                    </div>
                    <div class="px-3 py-1.5 bg-blue-300 text-white text-sm font-bold rounded-full">
                      {{ (predictions.top3.confidence * 100).toFixed(1) }}%
                    </div>
                  </div>

                  <!-- Disease Name -->
                  <div class="mb-4">
                    <div class="text-lg font-semibold text-gray-800 mb-3">{{ predictions.top3.label }}</div>
                    <div class="w-full bg-gray-200 rounded-full h-2.5 overflow-hidden">
                      <div
                        class="bg-gradient-to-r from-blue-300 to-blue-200 h-2.5 rounded-full transition-all duration-500"
                        :style="{ width: (predictions.top3.confidence * 100) + '%' }"></div>
                    </div>
                  </div>

                  <!-- Footer Button -->
                  <div class="mt-4 flex justify-end border-t border-blue-200 pt-2">
                    <button @click="openDetails(predictions.top3.label)"
                      class="text-sm font-semibold text-blue-800 px-4 py-1.5 rounded-lg hover:bg-blue-700 hover:text-white transition-all duration-200">
                      View Details
                    </button>
                  </div>
                </div>
              </div>
            </div>

            <!-- Disclaimer -->
            <div class="text-xs border border-blue-100 bg-blue-50 rounded-xl px-3 py-2 text-gray-700">
              <span class="font-semibold text-red-600">DISCLAIMER:</span>
              Derm-AI assists in identifying possible skin conditions but is not a
              substitute for professional medical advice.
            </div>
          </div>
        </transition>
      </div>
    </div>

    <!-- Crop Modal -->
    <transition name="scale-fade">
      <div v-if="showCropper"
        class="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center z-50 px-3">
        <div class="relative bg-white rounded-2xl shadow-2xl border border-blue-100 p-6 max-w-3xl w-full">
          <div class="w-full flex justify-between items-center mb-4">
            <h2 class="font-extrabold text-lg sm:text-xl text-blue-700">
              Crop Your Image
            </h2>
            <button @click="cancelCrop" :disabled="isLoading"
              class="text-gray-500 hover:text-gray-700 text-lg font-bold disabled:opacity-50">
              ✕
            </button>
          </div>

          <div
            class="w-full max-h-[60vh] flex justify-center items-center overflow-hidden rounded-xl bg-blue-50 border border-blue-200 shadow-inner mb-4">
            <img id="cropperImage" :src="tempImage" class="max-h-[60vh] w-auto object-contain" />
          </div>

          <div class="flex w-full justify-end space-x-3">
            <button @click="cancelCrop" :disabled="isLoading"
              class="px-5 py-2 bg-gray-200 text-gray-700 rounded-full hover:bg-gray-300 disabled:opacity-50">
              Cancel
            </button>
            <button @click="confirmCrop" :disabled="isLoading"
              class="px-5 py-2 bg-gradient-to-r from-blue-600 to-blue-400 text-white rounded-full hover:opacity-90 active:scale-95 transition disabled:opacity-50">
              Confirm
            </button>
          </div>
        </div>
      </div>
    </transition>

    <!-- Print Confirmation Modal -->
    <transition name="modal-fade">
      <div v-if="showPrintConfirm"
        class="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-[100] p-4"
        @click.self="showPrintConfirm = false">
        <div class="bg-white p-8 rounded-2xl shadow-2xl text-center max-w-sm w-full transform transition-all">
          <div class="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <svg class="w-8 h-8 text-blue-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M17 17h2a2 2 0 002-2v-4a2 2 0 00-2-2H5a2 2 0 00-2 2v4a2 2 0 002 2h2m2 4h6a2 2 0 002-2v-4a2 2 0 00-2-2H9a2 2 0 00-2 2v4a2 2 0 002 2zm8-12V5a2 2 0 00-2-2H9a2 2 0 00-2 2v4h10z" />
            </svg>
          </div>

          <h2 class="text-2xl font-bold text-gray-800 mb-2">Print Results?</h2>
          <p class="text-gray-600 mb-6">
            This will generate a PDF containing your analysis results. Make sure your printer is ready.
          </p>

          <div class="flex gap-3">
            <button @click="showPrintConfirm = false"
              class="flex-1 px-6 py-3 rounded-xl bg-gray-200 text-gray-800 font-semibold hover:bg-gray-300 transition-all duration-300">
              Cancel
            </button>
            <button @click="printResults"
              class="flex-1 px-6 py-3 rounded-xl bg-blue-500 text-white font-semibold hover:bg-blue-600 transition-all duration-300 transform hover:scale-105">
              Print
            </button>
          </div>
        </div>
      </div>
    </transition>
  </div>

  <!-- Disease Details Modal -->
  <div v-if="selectedDisease"
    class="fixed inset-0 bg-black/70 backdrop-blur-sm flex justify-center items-center z-50 p-4"
    @click.self="closeDetails">
    <div class="bg-white rounded-3xl max-w-4xl w-full shadow-2xl overflow-hidden max-h-[90vh] flex flex-col">

      <!-- Modal Header -->
      <div class="relative h-200 lg:h-250 overflow-hidden bg-gray-100">
        <img :src="selectedDisease.image" :alt="selectedDisease.name" class="w-full h-full object-cover"
          @error="handleImageError" loading="lazy" />
        <div class="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent"></div>

        <!-- Title Overlay -->
        <div class="absolute bottom-0 left-0 right-0 p-6">
          <h2 class="text-3xl lg:text-4xl font-bold text-white drop-shadow-lg">
            {{ selectedDisease.name }}
          </h2>
        </div>
      </div>

      <!-- Modal Content -->
      <div class="overflow-y-auto p-6 lg:p-8 space-y-6">
        <div class="h-0.5 bg-gradient-to-r from-transparent via-blue-400 to-transparent"></div>

        <div class="space-y-5 text-gray-700">
          <div>
            <p class="text-base lg:text-lg leading-relaxed text-justify">
              <span class="font-bold text-[#0E67F6] text-lg">Description:</span><br />
              {{ selectedDisease.description }}
            </p>
          </div>

          <div>
            <p class="text-base lg:text-lg leading-relaxed text-justify">
              <span class="font-bold text-[#0E67F6] text-lg">Cause:</span><br />
              {{ selectedDisease.cause }}
            </p>
          </div>

          <div>
            <p class="text-base lg:text-lg leading-relaxed text-justify">
              <span class="font-bold text-[#0E67F6] text-lg">Symptoms:</span><br />
              {{ selectedDisease.symptoms.join(', ') }}
            </p>
          </div>

          <div>
            <p class="text-base lg:text-lg leading-relaxed text-justify">
              <span class="font-bold text-[#0E67F6] text-lg">When to Seek Help:</span><br />
              {{ selectedDisease.should_seek_professional }}
            </p>
          </div>

          <div class="bg-blue-50 rounded-2xl p-5 border-l-4 border-[#0E67F6]">
            <p class="text-sm lg:text-base text-gray-600 italic leading-relaxed">
              <span class="font-bold text-[#0E67F6] not-italic">Reference:</span><br />
              {{ selectedDisease.references }}
            </p>
          </div>
        </div>
      </div>

      <!-- Modal Footer -->
      <div class="border-t border-gray-200 p-4 lg:p-6 bg-gray-50">
        <button @click="closeDetails" class="w-full py-3 lg:py-4 bg-gradient-to-r from-[#3F86F9] to-[#0E67F6] 
                   hover:from-[#0E67F6] hover:to-[#3F86F9] text-white font-bold text-base lg:text-lg
                   rounded-2xl shadow-lg hover:shadow-xl transition-all duration-300">
          Close
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
/* Smooth scaling for cropper modal */
.scale-fade-enter-active,
.scale-fade-leave-active {
  transition: all 0.4s ease;
}

.scale-fade-enter-from,
.scale-fade-leave-to {
  opacity: 0;
  transform: scale(0.95);
}

.fade-slide-enter-active {
  transition: all 0.6s ease;
}

.fade-slide-enter-from {
  opacity: 0;
  transform: translateY(20px);
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.slide-down-enter-active,
.slide-down-leave-active {
  transition: all 0.3s ease;
  max-height: 300px;
}

.slide-down-enter-from,
.slide-down-leave-to {
  opacity: 0;
  max-height: 0;
  overflow: hidden;
}

.loader-dots {
  display: flex;
  justify-content: center;
  align-items: center;
}

.loader-dots div,
.loader-dots::before,
.loader-dots::after {
  content: "";
  width: 10px;
  height: 10px;
  margin: 0 5px;
  background: linear-gradient(to right, #0e67f6, #6366f1);
  border-radius: 50%;
  animation: bounce 0.6s infinite alternate;
}

.loader-dots::before {
  animation-delay: 0s;
}

.loader-dots div {
  animation-delay: 0.2s;
}

.loader-dots::after {
  animation-delay: 0.4s;
}

@keyframes bounce {
  from {
    transform: translateY(0);
    opacity: 0.7;
  }

  to {
    transform: translateY(-12px);
    opacity: 1;
  }
}

.slide-up-enter-active,
.slide-up-leave-active {
  transition: all 0.3s ease;
}

.slide-up-enter-from,
.slide-up-leave-to {
  transform: translateY(100%);
}

.slide-up-enter-to,
.slide-up-leave-from {
  transform: translateY(0);
}

/* Smooth scroll behavior */
.overflow-y-auto {
  -webkit-overflow-scrolling: touch;
  scroll-behavior: smooth;
}

/* Custom scrollbar for mobile panel */
.overflow-y-auto::-webkit-scrollbar {
  width: 4px;
}

.overflow-y-auto::-webkit-scrollbar-track {
  background: transparent;
}

.overflow-y-auto::-webkit-scrollbar-thumb {
  background: #cbd5e1;
  border-radius: 2px;
}

.overflow-y-auto::-webkit-scrollbar-thumb:hover {
  background: #94a3b8;
}

/* Active state for buttons */
.active\:scale-98:active {
  transform: scale(0.98);
}

/* Modal fade transition */
.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.3s ease;
}

.modal-fade-enter-active .bg-white,
.modal-fade-leave-active .bg-white {
  transition: transform 0.3s ease;
}

.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}

.modal-fade-enter-from .bg-white,
.modal-fade-leave-to .bg-white {
  transform: scale(0.95);
}
</style>