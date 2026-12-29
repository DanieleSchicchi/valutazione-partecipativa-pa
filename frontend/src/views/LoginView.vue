<template>
  <div class="min-h-[85vh] flex items-center justify-center py-12 px-4 sm:px-6 lg:px-8">
    <div class="max-w-md w-full space-y-8 bg-white p-8 rounded-2xl shadow-xl border border-slate-200">
      
      <!-- Logo & Title -->
      <div class="text-center">
        <div class="w-16 h-16 rounded-xl bg-gradient-to-br from-italia-blue to-italia-dark ring-2 ring-brand-accent/40 mx-auto flex items-center justify-center shadow-lg mb-4">
          <span class="text-white text-2xl font-black tracking-wider">{{ branding.org_acronym }}</span>
        </div>
        <div class="text-xs font-bold uppercase tracking-widest text-slate-500 mb-1">
          {{ branding.org_name }}
        </div>
        <h2 class="text-2xl font-extrabold text-italia-dark">
          Valutazione Partecipativa
        </h2>
        <p class="mt-1 text-xs text-slate-500">
          Accesso riservato alla Struttura di Coordinamento e ai Referenti delle Strutture
        </p>
      </div>

      <!-- Error alert -->
      <div v-if="error" class="p-3 bg-red-50 border border-red-200 text-red-700 text-xs rounded-lg flex items-center space-x-2">
        <svg class="w-4 h-4 shrink-0 text-red-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
        </svg>
        <span>{{ error }}</span>
      </div>

      <!-- Form -->
      <form class="mt-6 space-y-4" @submit.prevent="handleLogin">
        <div>
          <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
            Email Istituzionale
          </label>
          <input 
            v-model="email" 
            type="email" 
            required 
            autocomplete="username"
            :placeholder="`es. ${branding.org_email || 'nome.cognome@ente.example.it'}`"
            class="w-full text-sm px-3.5 py-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue focus:border-italia-blue transition-colors"
          />
        </div>

        <div>
          <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
            Password
          </label>
          <input 
            v-model="password" 
            type="password" 
            required 
            autocomplete="current-password"
            placeholder="••••••••"
            class="w-full text-sm px-3.5 py-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue focus:border-italia-blue transition-colors"
          />
        </div>

        <button 
          type="submit" 
          :disabled="loading"
          class="w-full py-2.5 px-4 rounded-lg bg-italia-blue hover:bg-italia-dark text-white text-sm font-bold shadow-md hover:shadow-lg transition-all disabled:opacity-50 flex items-center justify-center space-x-2"
        >
          <span v-if="loading">Accesso in corso...</span>
          <span v-else>Accedi alla Piattaforma</span>
        </button>
      </form>

      <div class="pt-4 border-t border-slate-100 text-center text-[11px] text-slate-400">
        Per assistenza sulle credenziali di accesso rivolgiti alla Struttura di Coordinamento
        <template v-if="branding.org_email">
          (<a :href="`mailto:${branding.org_email}`" class="text-italia-blue hover:underline">{{ branding.org_email }}</a>)
        </template>.
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '../stores/auth'
import { useBranding } from '../stores/branding'

const router = useRouter()
const { login } = useAuth()
const { branding } = useBranding()

const email = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

async function handleLogin() {
  error.value = ''
  loading.value = true
  try {
    const user = await login(email.value, password.value)
    if (user.role === 'COORDINATORE') {
      router.push('/dashboard')
    } else {
      router.push('/dipartimento')
    }
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}
</script>
