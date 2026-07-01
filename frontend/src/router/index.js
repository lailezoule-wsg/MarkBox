import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/pages/Login.vue'),
  },
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    redirect: '/dashboard',
    meta: { requiresAuth: true },
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/pages/Dashboard.vue'),
      },
      {
        path: 'bookmarks',
        name: 'Bookmarks',
        component: () => import('@/pages/BookmarkList.vue'),
      },
      {
        path: 'bookmarks/:id',
        name: 'BookmarkDetail',
        component: () => import('@/pages/BookmarkDetail.vue'),
      },
      {
        path: 'categories',
        name: 'Categories',
        component: () => import('@/pages/Categories.vue'),
      },
      {
        path: 'tags',
        name: 'Tags',
        component: () => import('@/pages/Tags.vue'),
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('@/pages/Profile.vue'),
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('access_token')
  if (to.meta.requiresAuth && !token) {
    next('/login')
  } else if (to.meta.requiresAuth && token) {
    try {
      const payload = JSON.parse(atob(token.split('.')[1]))
      if (payload.exp * 1000 < Date.now()) {
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        next('/login')
      } else {
        next()
      }
    } catch {
      next()
    }
  } else if (to.path === '/login' && token) {
    next('/dashboard')
  } else {
    next()
  }
})

export default router
