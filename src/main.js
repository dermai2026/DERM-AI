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

init()
