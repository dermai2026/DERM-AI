import { ref, watch, onMounted } from 'vue';

const isDarkMode = ref(false);

export function useDarkMode() {
  const toggleDarkMode = () => {
    isDarkMode.value = !isDarkMode.value;
    updateDarkMode();
  };

  const updateDarkMode = () => {
    if (isDarkMode.value) {
      document.documentElement.classList.add('dark');
      localStorage.setItem('darkMode', 'true');
    } else {
      document.documentElement.classList.remove('dark');
      localStorage.setItem('darkMode', 'false');
    }
  };

  const initDarkMode = () => {
    // Check localStorage first
    const savedMode = localStorage.getItem('darkMode');
    
    if (savedMode !== null) {
      isDarkMode.value = savedMode === 'true';
    } else {
      // Check system preference
      isDarkMode.value = window.matchMedia('(prefers-color-scheme: dark)').matches;
    }
    
    updateDarkMode();
  };

  // Watch for changes
  watch(isDarkMode, () => {
    updateDarkMode();
  });

  return {
    isDarkMode,
    toggleDarkMode,
    initDarkMode
  };
}