import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/Home.vue'
import About from '../views/About.vue'
import Guide from '../views/Guide.vue'
import Register from '../views/Register.vue'
import Login from '../views/Login.vue'
import Scan from '../views/Scan.vue'
const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/about',
      name: 'about',
      component: About,
    },
    {
    path: '/scan',
    name: 'scan',
    component:  Scan,
   },
    {
      path: '/guide',
      name: 'guide',
      component: Guide,
   },
    {
    path: '/register',
    name: 'instructioregisterns',
    component:  Register,
   }, 
   {
    path: '/login',
    name: 'login',
    component:  Login,
   }, 
  ],
})

export default router
