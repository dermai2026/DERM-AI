import { createRouter, createWebHistory, createWebHashHistory } from "vue-router"
import { supabase } from "@/supabase"

import Home from "../views/Home.vue"
import About from "../views/About.vue"
import Guide from "../views/Guide.vue"
import Register from "../views/Register.vue"
import Login from "../views/Login.vue"
import Scan from "../views/Scan.vue"
import PrivacyNoticePage from "../views/PrivacyNoticePage.vue"

const isElectron = navigator.userAgent.includes('Electron')

const router = createRouter({
  history: isElectron
    ? createWebHashHistory()
    : createWebHistory(import.meta.env.BASE_URL),
  routes: [ 
    { path: "/", redirect: "/home" },
    { path: "/home", name: "home", component: Home },
    { path: "/about", name: "about", component: About },
    { path: "/scan", name: "scan", component: Scan, meta: { requiresAuth: true } },
    { path: "/guide", name: "guide", component: Guide },
    { path: "/register", name: "register", component: Register },
    { path: "/login", name: "login", component: Login },
    { path: "/PrivacyNoticePage", name: "notice", component: PrivacyNoticePage },
    { path: "/gallery", name: "gallery", component: () => import("../views/Gallery.vue"), meta: { requiresAuth: true } },
  ],
  // 📜 Scroll behavior - always scroll to top on navigation
  scrollBehavior(to, from, savedPosition) {
    // If user clicked browser back/forward, restore their position
    if (savedPosition) {
      return savedPosition
    }
    
    // If navigating to a hash link (e.g., /page#section)
    if (to.hash) {
      return {
        el: to.hash,
        behavior: 'smooth',
      }
    }
    
    // Default: scroll to top with smooth animation
    return { top: 0, behavior: 'smooth' }
  }
})

// 🔒 Auth guard
router.beforeEach(async (to, from, next) => {
  const { data: { session } } = await supabase.auth.getSession()

  if (to.meta.requiresAuth && !session) {
    next("/login")
  } else if ((to.path === "/login" || to.path === "/register") && session) {
    next("/home")
  } else {
    next()
  }
})



export default router