import { createRouter, createWebHistory } from 'vue-router'
import { useAuth } from '../stores/auth'

import LoginView from '../views/LoginView.vue'
import CoordinatorDashboard from '../views/CoordinatorDashboard.vue'
import DepartmentView from '../views/DepartmentView.vue'

const routes = [
  {
    path: '/login',
    name: 'login',
    component: LoginView,
    meta: { public: true }
  },
  {
    path: '/',
    redirect: () => {
      const { isAuthenticated, isCoordinator } = useAuth()
      if (!isAuthenticated.value) return '/login'
      return isCoordinator.value ? '/dashboard' : '/dipartimento'
    }
  },
  {
    path: '/dashboard',
    name: 'coordinator-dashboard',
    component: CoordinatorDashboard,
    meta: { requiresAuth: true, coordinatorOnly: true }
  },
  {
    path: '/gestione',
    redirect: '/referenti'
  },
  {
    path: '/referenti',
    name: 'referents-registry',
    component: () => import('../views/ReferentsRegistryView.vue'),
    meta: { requiresAuth: true, coordinatorOnly: true }
  },
  {
    path: '/strutture',
    name: 'structures-management',
    component: () => import('../views/StructuresManagementView.vue'),
    meta: { requiresAuth: true, coordinatorOnly: true }
  },
  {
    path: '/dipartimenti',
    redirect: '/strutture'
  },
  {
    path: '/controllo-cicli',
    name: 'campaigns-control',
    component: () => import('../views/CampaignsControlView.vue'),
    meta: { requiresAuth: true, coordinatorOnly: true }
  },
  {
    path: '/campagne',
    redirect: '/controllo-cicli'
  },
  {
    path: '/comunicazioni',
    name: 'coordination-communications',
    component: () => import('../views/CommunicationsView.vue'),
    meta: { requiresAuth: true, coordinatorOnly: true }
  },
  {
    path: '/modelli',
    redirect: '/comunicazioni'
  },
  {
    path: '/modelli-comunicazioni',
    redirect: '/comunicazioni'
  },
  {
    path: '/stampa',
    redirect: '/dashboard'
  },
  {
    path: '/dossier',
    redirect: '/dashboard'
  },
  {
    path: '/dipartimento',
    name: 'department-own',
    component: DepartmentView,
    meta: { requiresAuth: true }
  },
  {
    path: '/dipartimento/:id',
    name: 'department-detail',
    component: DepartmentView,
    meta: { requiresAuth: true }
  },
  {
    path: '/dipartimento/:id/riepilogo-pdf',
    redirect: to => `/dipartimento/${to.params.id}`
  },
  {
    path: '/segnalazioni',
    name: 'support-tickets',
    component: () => import('../views/SupportTicketsView.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/segnala-bug',
    name: 'bug-reports',
    component: () => import('../views/BugReportsView.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const { isAuthenticated, isCoordinator } = useAuth()

  if (to.meta.requiresAuth && !isAuthenticated.value) {
    return next('/login')
  }

  if (to.meta.coordinatorOnly && !isCoordinator.value) {
    return next('/dipartimento')
  }

  if (to.name === 'login' && isAuthenticated.value) {
    return next(isCoordinator.value ? '/dashboard' : '/dipartimento')
  }

  next()
})

export default router
