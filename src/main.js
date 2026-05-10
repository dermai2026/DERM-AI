// src/main.js
import "./assets/main.css"
import { createApp } from "vue"
import App from "./App.vue"
import router from "./router"
import { supabase } from "@/supabase"

let app

async function init() {
  const { data: { session } } = await supabase.auth.getSession()

  if (!app) {
    app = createApp(App)
    app.use(router)
    app.mount("#app")
  }
  supabase.auth.onAuthStateChange((_event, session) => {
    console.log("Auth state changed:", _event, session)
  })
}

window.addEventListener('oauth-callback', async (e) => {
  const url = e.detail;
  const hashPart = url.includes('#') ? url.split('#')[1] : url.split('?')[1];
  const params = new URLSearchParams(hashPart);
  const access_token = params.get('access_token');
  const refresh_token = params.get('refresh_token');

  if (access_token && refresh_token) {
    const { error } = await supabase.auth.setSession({ access_token, refresh_token });
    if (!error) {
      console.log('OAuth session set successfully');
      window.sessionReady = true; // ✅ flag BEFORE navigating
      window.location.hash = '#/home';
    }
  }
});

init()
