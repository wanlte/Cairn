import { createRouter, createWebHistory } from 'vue-router'
import { auth } from './stores/auth'
import DataView from './views/DataView.vue'
import HomeView from './views/HomeView.vue'
import LabView from './views/LabView.vue'
import ProfileView from './views/ProfileView.vue'
import LoginView from './views/LoginView.vue'
import ReviewReportView from './views/ReviewReportView.vue'

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/login', name: 'login', component: LoginView },
    { path: '/intro', name: 'intro', component: () => import('./views/IntroView.vue') },
    { path: '/', redirect: '/plans' },
    { path: '/plans', name: 'plans', component: HomeView, meta: { requiresAuth: true } },
    { path: '/profile', name: 'profile', component: ProfileView, meta: { requiresAuth: true } },
    {
      path: '/profile/summary',
      name: 'profile-summary',
      component: () => import('./views/ProfileSummaryView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/html-artifact/:messageId',
      name: 'html-artifact',
      component: () => import('./views/HtmlArtifactView.vue'),
      meta: { requiresAuth: true },
    },
    { path: '/reports', name: 'reports', component: ReviewReportView, meta: { requiresAuth: true } },
    { path: '/data', name: 'data', component: DataView, meta: { requiresAuth: true } },
    {
      path: '/knowledge',
      name: 'knowledge',
      component: () => import('./views/KnowledgeView.vue'),
      meta: { requiresAuth: true },
    },
    { path: '/lab', name: 'lab', component: LabView, meta: { requiresAuth: true } },
    { path: '/data/sources', name: 'data-sources', component: () => import('./views/DataSourcesView.vue'), meta: { requiresAuth: true } },
    { path: '/data/vault', name: 'vault-export', component: () => import('./views/VaultExportView.vue'), meta: { requiresAuth: true } },
    { path: '/data/graph', name: 'graph-explore', component: () => import('./views/GraphExploreView.vue'), meta: { requiresAuth: true } },
    { path: '/settings/privacy', name: 'privacy-settings', component: () => import('./views/PrivacySettingsView.vue'), meta: { requiresAuth: true } },
    {
      path: '/metrics',
      name: 'metrics',
      component: () => import('./views/MetricsView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/reports/:id',
      name: 'report-detail',
      component: ReviewReportView,
      meta: { requiresAuth: true },
    },
    { path: '/home', redirect: '/plans' },
    { path: '/import', redirect: '/data' },
    { path: '/review', redirect: '/reports' },
    { path: '/chat', redirect: '/plans' },
    { path: '/settings', redirect: '/settings/privacy' },
  ],
})

router.beforeEach((to) => {
  if (to.name === 'plans' && !auth.isLoggedIn.value) {
    return { name: 'intro' }
  }
  if (to.meta.requiresAuth && !auth.isLoggedIn.value) {
    return { name: 'login' }
  }
  if (to.name === 'login' && auth.isLoggedIn.value) {
    return { name: 'plans' }
  }
  return true
})
