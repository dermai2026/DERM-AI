import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import About from '../views/About.vue'
import Guide from '../views/Guide.vue'
import Register from '../views/Register.vue'
import Login from '../views/Login.vue'
import Scan from '../views/Scan.vue'
import PrivacyNotice from '../views/PrivacyNotice.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      redirect: '/home', // ✅ Default route to Home
    },
    {
      path: '/home',
      name: 'home',
      component: Home,
    },
    {
      path: '/about',
      name: 'about',
      component: About,
    },
    {
      path: '/scan',
      name: 'scan',
      component: Scan, // ✅ Used by Continue button from Live/Upload
    },
    {
      path: '/guide',
      name: 'guide',
      component: Guide,
    },
    {
      path: '/register',
      name: 'register',
      component: Register,
    },
    {
      path: '/login',
      name: 'login',
      component: Login,
    },
    {
      path: '/notice',
      name: 'notice',
      component: PrivacyNotice,
    },
    
  ],
})

export default router
