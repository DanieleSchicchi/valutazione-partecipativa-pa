<template>
  <header class="bg-white border-b border-slate-200 shadow-sm sticky top-0 z-30 no-print">
    <!-- Top Institutional Bar (Tricolore & Brand Accent) -->
    <div class="h-1.5 w-full flex">
      <div class="h-full bg-emerald-600 flex-1"></div>
      <div class="h-full bg-white flex-1"></div>
      <div class="h-full bg-red-600 flex-1"></div>
      <div class="h-full bg-brand-accent flex-1"></div>
      <div class="h-full bg-brand-secondary flex-1"></div>
    </div>

    <!-- Main Header -->
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-3.5 flex flex-col md:flex-row md:items-center md:justify-between gap-4">
      <!-- Institutional Logo and Titles -->
      <div class="flex items-center space-x-3.5">
        <router-link to="/" class="flex items-center space-x-3 group">
          <div class="w-12 h-12 rounded-lg bg-gradient-to-br from-italia-blue to-italia-dark ring-2 ring-brand-accent/40 flex items-center justify-center shadow-md p-1 group-hover:scale-105 transition-transform">
            <div class="w-full h-full border border-white/40 rounded flex items-center justify-center font-bold text-white text-lg tracking-wider">
              {{ branding.org_acronym }}
            </div>
          </div>
          <div>
            <div class="text-xs uppercase tracking-wider font-semibold text-slate-500 flex items-center gap-1.5">
              <span>{{ branding.org_name }}</span>
              <template v-if="branding.org_subtitle">
                <span class="text-slate-300">•</span>
                <span>{{ branding.org_subtitle }}</span>
              </template>
            </div>
            <h1 class="text-lg md:text-xl font-bold text-italia-dark leading-tight group-hover:text-italia-blue transition-colors">
              Valutazione Partecipativa
            </h1>
            <p class="text-xs text-slate-500 hidden sm:block">
              Piattaforma di Monitoraggio e Rendicontazione delle 5 Fasi
            </p>
          </div>
        </router-link>
      </div>

      <!-- Navigation & User Info -->
      <div v-if="isAuthenticated" class="flex items-center space-x-3 self-end md:self-center">
        <!-- Quick links -->
        <router-link 
          v-if="isCoordinator" 
          to="/dashboard"
          class="px-3 py-1.5 text-xs font-semibold rounded-md transition-colors"
          :class="$route.name === 'coordinator-dashboard' ? 'bg-italia-light text-italia-dark' : 'text-slate-600 hover:text-italia-blue hover:bg-slate-100'"
        >
          Matrice Monitoraggio
        </router-link>

        <!-- Dropdown "Gestione" per Coordinamento -->
        <div v-if="isCoordinator" class="relative" ref="gestioneDropdownRef">
          <button
            @click="isGestioneMenuOpen = !isGestioneMenuOpen"
            class="px-3 py-1.5 text-xs font-semibold rounded-md transition-colors flex items-center space-x-1.5 cursor-pointer"
            :class="(isGestioneActive || isGestioneMenuOpen) ? 'bg-italia-light text-italia-dark font-bold' : 'text-slate-600 hover:text-italia-blue hover:bg-slate-100'"
            title="Funzioni gestionali per il Coordinamento"
          >
            <span>⚙️ Gestione</span>
            <svg class="w-3.5 h-3.5 transition-transform duration-200" :class="isGestioneMenuOpen ? 'rotate-180' : ''" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/>
            </svg>
          </button>

          <!-- Dropdown menu -->
          <div
            v-if="isGestioneMenuOpen"
            class="absolute left-0 mt-2 w-72 bg-white rounded-xl shadow-2xl border border-slate-200 py-1.5 z-50 animate-fade-in"
          >
            <div class="px-3.5 py-1.5 text-[10px] font-bold uppercase tracking-wider text-slate-400 border-b border-slate-100 flex items-center justify-between">
              <span>Pannello Gestionale</span>
              <span class="text-italia-blue font-mono text-[9px]">Coordinamento</span>
            </div>

            <router-link
              to="/referenti"
              @click="isGestioneMenuOpen = false"
              class="flex items-start space-x-3 px-3.5 py-2.5 hover:bg-slate-50 transition-colors group"
              :class="$route.name === 'referents-registry' ? 'bg-blue-50/70 text-italia-dark font-bold' : 'text-slate-700'"
            >
              <span class="text-lg shrink-0">👥</span>
              <div>
                <div class="text-xs font-bold group-hover:text-italia-blue transition-colors">Gestione Referenti</div>
                <div class="text-[11px] text-slate-500 font-normal">Anagrafica contatti e censimento referenti dipartimentali</div>
              </div>
            </router-link>

            <router-link
              to="/strutture"
              @click="isGestioneMenuOpen = false"
              class="flex items-start space-x-3 px-3.5 py-2.5 hover:bg-slate-50 transition-colors group border-t border-slate-50"
              :class="$route.name === 'structures-management' ? 'bg-blue-50/70 text-italia-dark font-bold' : 'text-slate-700'"
            >
              <span class="text-lg shrink-0">🏛️</span>
              <div>
                <div class="text-xs font-bold group-hover:text-italia-blue transition-colors">Gestione Strutture</div>
                <div class="text-[11px] text-slate-500 font-normal">Perimetro partecipanti per anno e importazione CSV</div>
              </div>
            </router-link>

            <router-link
              to="/controllo-cicli"
              @click="isGestioneMenuOpen = false"
              class="flex items-start space-x-3 px-3.5 py-2.5 hover:bg-slate-50 transition-colors group border-t border-slate-50"
              :class="$route.name === 'campaigns-control' ? 'bg-blue-50/70 text-italia-dark font-bold' : 'text-slate-700'"
            >
              <span class="text-lg shrink-0">📅</span>
              <div>
                <div class="text-xs font-bold group-hover:text-italia-blue transition-colors">Controllo Annualità</div>
                <div class="text-[11px] text-slate-500 font-normal">Apertura, chiusura, sospensione e nuova annualità</div>
              </div>
            </router-link>

            <router-link
              to="/comunicazioni"
              @click="isGestioneMenuOpen = false"
              class="flex items-start space-x-3 px-3.5 py-2.5 hover:bg-slate-50 transition-colors group border-t border-slate-50"
              :class="$route.name === 'coordination-communications' ? 'bg-blue-50/70 text-italia-dark font-bold' : 'text-slate-700'"
            >
              <span class="text-lg shrink-0">✉️</span>
              <div>
                <div class="text-xs font-bold group-hover:text-italia-blue transition-colors">Modelli & Comunicazioni</div>
                <div class="text-[11px] text-slate-500 font-normal">Avvisi fasi, modelli precompilati referenti e creazione template</div>
              </div>
            </router-link>

            <div class="px-3.5 py-1 text-[10px] font-bold uppercase tracking-wider text-slate-400 border-t border-slate-200 mt-1">
              Supporto Tecnico Piattaforma
            </div>

            <router-link
              to="/segnala-bug"
              @click="isGestioneMenuOpen = false"
              class="flex items-start space-x-3 px-3.5 py-2.5 hover:bg-slate-50 transition-colors group"
              :class="$route.name === 'bug-reports' ? 'bg-blue-50/70 text-italia-dark font-bold' : 'text-slate-700'"
            >
              <span class="text-lg shrink-0">🐛</span>
              <div>
                <div class="text-xs font-bold group-hover:text-italia-blue transition-colors">Segnalazione Bug</div>
                <div class="text-[11px] text-slate-500 font-normal">Segnala anomalie tecniche o malfunzionamenti software</div>
              </div>
            </router-link>
          </div>
        </div>

        <router-link 
          v-if="!isCoordinator" 
          to="/dipartimento"
          class="px-3 py-1.5 text-xs font-semibold rounded-md transition-colors"
          :class="($route.name === 'department-own' || $route.name === 'department-detail') ? 'bg-italia-light text-italia-dark' : 'text-slate-600 hover:text-italia-blue hover:bg-slate-100'"
        >
          Scheda Valutazione
        </router-link>

        <router-link 
          to="/segnalazioni"
          class="px-3 py-1.5 text-xs font-semibold rounded-md transition-colors flex items-center space-x-1"
          :class="$route.name === 'support-tickets' ? 'bg-italia-light text-italia-dark' : 'text-slate-600 hover:text-italia-blue hover:bg-slate-100'"
        >
          <span>{{ isCoordinator ? 'Segnalazioni & Helpdesk' : 'Segnalazioni' }}</span>
        </router-link>

        <!-- Quick "Segnala Problema" Button (solo per Referenti) -->
        <button
          v-if="!isCoordinator"
          @click="isReportModalOpen = true"
          title="Invia una segnalazione di problema o richiesta supporto"
          class="px-2.5 py-1.5 rounded-lg bg-amber-50 hover:bg-amber-100 text-amber-900 border border-amber-300 text-xs font-bold transition-all shadow-xs flex items-center space-x-1"
        >
          <span>⚠️</span>
          <span class="hidden lg:inline">Segnala Problema</span>
        </button>

        <!-- User profile badge -->
        <div class="flex items-center space-x-2.5 pl-2 border-l border-slate-200">
          <div class="text-right hidden sm:block">
            <div class="text-xs font-bold text-slate-800">{{ user?.fullName }}</div>
            <div class="text-[11px] text-slate-500 truncate max-w-[200px]">
              {{ user?.departmentName || (isCoordinator ? (branding.org_subtitle || 'Coordinamento') : 'Referente') }}
            </div>
          </div>
          <span 
            class="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full"
            :class="isCoordinator ? 'bg-italia-blue text-white' : 'bg-emerald-100 text-emerald-800 border border-emerald-300'"
          >
            {{ isCoordinator ? 'Coordinamento' : 'Referente' }}
          </span>

          <button 
            @click="handleLogout" 
            title="Esci dalla sessione"
            class="p-1.5 text-slate-400 hover:text-red-600 hover:bg-red-50 rounded-md transition-colors"
          >
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1"/>
            </svg>
          </button>
        </div>
      </div>
    </div>

    <!-- Quick Support Report Modal -->
    <SupportReportModal
      :is-open="isReportModalOpen"
      @close="isReportModalOpen = false"
      @created="onTicketCreated"
    />
  </header>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuth } from '../stores/auth'
import { useBranding } from '../stores/branding'
import SupportReportModal from './SupportReportModal.vue'

const router = useRouter()
const route = useRoute()
const { user, isAuthenticated, isCoordinator, logout } = useAuth()
const { branding } = useBranding()
const isReportModalOpen = ref(false)

const isGestioneMenuOpen = ref(false)
const gestioneDropdownRef = ref(null)

const isGestioneActive = computed(() => {
  return ['referents-registry', 'structures-management', 'campaigns-control', 'coordination-communications'].includes(route.name)
})

function handleClickOutside(event) {
  if (gestioneDropdownRef.value && !gestioneDropdownRef.value.contains(event.target)) {
    isGestioneMenuOpen.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})

function onTicketCreated() {
  // If we are currently on the tickets page, we might reload or let user navigate
}

function handleLogout() {
  logout()
  router.push('/login')
}
</script>
