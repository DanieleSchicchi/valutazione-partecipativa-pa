<template>
  <div class="space-y-6">
    <!-- Header & Breadcrumbs -->
    <div class="bg-white p-6 rounded-2xl shadow-sm border border-slate-200">
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div class="flex items-center space-x-2 text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">
            <span>{{ branding.org_name }}</span>
            <template v-if="branding.org_subtitle">
              <span>•</span>
              <span>{{ branding.org_subtitle }}</span>
            </template>
            <span>•</span>
            <span class="text-italia-blue">Assistenza &amp; Supporto</span>
          </div>
          <h2 class="text-2xl font-black text-italia-dark tracking-tight">
            {{ isCoordinator ? 'Gestione Segnalazioni e Richieste di Supporto' : 'Le Mie Segnalazioni di Problema' }}
          </h2>
          <p class="text-sm text-slate-600 mt-1">
            Canale istituzionale per la segnalazione di problemi tecnici, chiarimenti metodologici sulle 5 fasi o difficoltà di compilazione.
          </p>
        </div>

        <div v-if="!isCoordinator" class="flex items-center gap-3">
          <button
            @click="isModalOpen = true"
            class="px-4 py-2.5 rounded-lg bg-italia-blue hover:bg-italia-dark text-white text-xs font-bold shadow-md hover:shadow-lg transition-all flex items-center space-x-2"
          >
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
            </svg>
            <span>+ Invia Nuova Segnalazione</span>
          </button>
        </div>
      </div>

      <!-- Counters -->
      <div class="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-6 pt-6 border-t border-slate-100">
        <div class="bg-slate-50 p-3.5 rounded-xl border border-slate-200">
          <div class="text-[10px] font-bold text-slate-500 uppercase tracking-wider">Totale Segnalazioni</div>
          <div class="text-2xl font-black text-slate-900 mt-0.5">{{ tickets.length }}</div>
          <div class="text-[10px] text-slate-500 mt-0.5">Richieste registrate</div>
        </div>

        <div class="bg-slate-50 p-3.5 rounded-xl border border-slate-200">
          <div class="text-[10px] font-bold text-red-600 uppercase tracking-wider">Aperte / Da Gestire</div>
          <div class="text-2xl font-black text-red-600 mt-0.5">{{ openCount }}</div>
          <div class="text-[10px] text-slate-500 mt-0.5">In attesa di riscontro</div>
        </div>

        <div class="bg-slate-50 p-3.5 rounded-xl border border-slate-200">
          <div class="text-[10px] font-bold text-amber-600 uppercase tracking-wider">In Gestione</div>
          <div class="text-2xl font-black text-amber-600 mt-0.5">{{ inProgressCount }}</div>
          <div class="text-[10px] text-slate-500 mt-0.5">Presa in carico attiva</div>
        </div>

        <div class="bg-slate-50 p-3.5 rounded-xl border border-slate-200">
          <div class="text-[10px] font-bold text-emerald-600 uppercase tracking-wider">Risolte</div>
          <div class="text-2xl font-black text-emerald-600 mt-0.5">{{ resolvedCount }}</div>
          <div class="text-[10px] text-slate-500 mt-0.5">Interventi completati</div>
        </div>
      </div>
    </div>

    <!-- Filters Bar -->
    <div class="bg-white p-4 rounded-xl shadow-sm border border-slate-200 flex flex-col md:flex-row md:items-center justify-between gap-4">
      <div class="flex flex-wrap items-center gap-3 flex-1">
        <!-- Status filter -->
        <div class="w-full sm:w-48">
          <select
            v-model="filterStatus"
            @change="loadTickets"
            class="w-full text-xs px-3 py-2 rounded-lg border border-slate-300 bg-white focus:outline-none focus:ring-2 focus:ring-italia-blue"
          >
            <option value="">Tutti gli Stati</option>
            <option value="APERTA">Aperte</option>
            <option value="IN_GESTIONE">In Gestione</option>
            <option value="RISOLTA">Risolte</option>
          </select>
        </div>

        <!-- Category filter -->
        <div class="w-full sm:w-52">
          <select
            v-model="filterCategory"
            @change="loadTickets"
            class="w-full text-xs px-3 py-2 rounded-lg border border-slate-300 bg-white focus:outline-none focus:ring-2 focus:ring-italia-blue"
          >
            <option value="">Tutte le Categorie</option>
            <option value="TECNICO">Problema Tecnico</option>
            <option value="METODOLOGICO">Chiarimento 5 Fasi</option>
            <option value="ACCESSO">Utenze e Accesso</option>
            <option value="ALTRO">Altro</option>
          </select>
        </div>

        <!-- Department filter for Coordinator -->
        <div v-if="isCoordinator" class="w-full sm:w-64">
          <select
            v-model="filterDept"
            @change="loadTickets"
            class="w-full text-xs px-3 py-2 rounded-lg border border-slate-300 bg-white focus:outline-none focus:ring-2 focus:ring-italia-blue"
          >
            <option :value="null">Tutte le Strutture</option>
            <option v-for="d in departments" :key="d.id" :value="d.id">
              {{ d.name }} [{{ d.code }}]
            </option>
          </select>
        </div>
      </div>

      <button
        @click="loadTickets"
        class="text-xs font-semibold text-slate-500 hover:text-italia-blue flex items-center space-x-1"
      >
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/>
        </svg>
        <span>Aggiorna</span>
      </button>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="text-center py-12 bg-white rounded-2xl border border-slate-200">
      <div class="inline-block animate-spin rounded-full h-8 w-8 border-4 border-italia-blue border-t-transparent mb-3"></div>
      <p class="text-xs text-slate-500 font-semibold">Caricamento segnalazioni in corso...</p>
    </div>

    <!-- Empty State -->
    <div v-else-if="tickets.length === 0" class="text-center py-16 bg-white rounded-2xl border border-slate-200 p-6 space-y-3">
      <div class="w-12 h-12 bg-slate-100 text-slate-400 rounded-full flex items-center justify-center text-xl mx-auto">
        💬
      </div>
      <h3 class="text-sm font-bold text-slate-800">Nessuna segnalazione registrata</h3>
      <p class="text-xs text-slate-500 max-w-sm mx-auto">
        Non sono presenti segnalazioni aperte o richieste di assistenza per i filtri selezionati.
      </p>
      <button
        v-if="!isCoordinator"
        @click="isModalOpen = true"
        class="px-4 py-2 bg-italia-blue hover:bg-italia-dark text-white rounded-lg text-xs font-bold transition-all shadow-sm"
      >
        Invia una Segnalazione
      </button>
    </div>

    <!-- Tickets List -->
    <div v-else class="space-y-4">
      <div 
        v-for="t in tickets" 
        :key="t.id"
        class="bg-white rounded-2xl border border-slate-200 shadow-sm p-5 space-y-4 hover:shadow-md transition-shadow"
      >
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 pb-3">
          <div class="flex flex-wrap items-center gap-2">
            <span class="text-xs font-mono font-black text-slate-700 bg-slate-100 px-2 py-0.5 rounded">
              #{{ t.id }}
            </span>
            <span 
              class="text-[10px] font-extrabold uppercase px-2 py-0.5 rounded"
              :class="getStatusBadgeClass(t.status)"
            >
              {{ getStatusLabel(t.status) }}
            </span>
            <span 
              class="text-[10px] font-bold uppercase px-2 py-0.5 rounded bg-slate-100 text-slate-700 border border-slate-200"
            >
              {{ getCategoryLabel(t.category) }}
            </span>
            <span 
              v-if="t.priority === 'URGENTE'"
              class="text-[10px] font-black uppercase px-2 py-0.5 rounded bg-red-100 text-red-800 border border-red-300"
            >
              ⚠️ Urgente
            </span>
            <span v-if="t.phase_number" class="text-[10px] font-semibold text-slate-500 bg-slate-50 px-2 py-0.5 rounded border border-slate-200">
              Fase {{ t.phase_number }}
            </span>
          </div>

          <div class="text-[11px] text-slate-400">
            Registrata il {{ formatDateTime(t.created_at) }}
          </div>
        </div>

        <!-- Title & Description -->
        <div>
          <h3 class="text-sm font-bold text-slate-900">{{ t.title }}</h3>
          <p class="text-xs text-slate-700 leading-relaxed whitespace-pre-wrap mt-1 bg-slate-50/60 p-3 rounded-xl border border-slate-200">
            {{ t.description }}
          </p>
        </div>

        <!-- Submitter & Department Info -->
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-xs text-slate-500 pt-1">
          <div class="flex flex-wrap items-center gap-x-4 gap-y-1">
            <span><strong>Segnalato da:</strong> {{ t.user_name }} ({{ t.department_name || branding.org_name }})</span>
            <span v-if="t.contact_email">✉ {{ t.contact_email }}</span>
            <span v-if="t.contact_phone">📞 {{ t.contact_phone }}</span>
          </div>
        </div>

        <!-- Resolution Notes (if present) -->
        <div v-if="t.resolution_notes || t.status === 'RISOLTA'" class="p-3.5 bg-emerald-50/80 border border-emerald-200 rounded-xl text-xs space-y-1">
          <div class="flex items-center justify-between text-emerald-900 font-bold text-[11px]">
            <span>✓ Riscontro della Struttura di Coordinamento</span>
            <span v-if="t.resolved_at" class="font-normal text-slate-500 text-[10px]">
              Risolta il {{ formatDateTime(t.resolved_at) }} da {{ t.resolved_by_name || 'Struttura di Coordinamento' }}
            </span>
          </div>
          <p class="text-slate-800 leading-snug">{{ t.resolution_notes || 'Segnalazione gestita e chiusa.' }}</p>
        </div>

        <!-- Actions for Coordinator -->
        <div v-if="isCoordinator" class="pt-3 border-t border-slate-100 flex flex-wrap items-center justify-between gap-2">
          <div class="flex items-center space-x-2">
            <button
              v-if="t.status === 'APERTA'"
              @click="updateStatus(t.id, 'IN_GESTIONE')"
              class="px-3 py-1.5 rounded-lg bg-amber-50 hover:bg-amber-100 text-amber-900 border border-amber-300 text-xs font-bold transition-colors"
            >
              Prendi in Carico
            </button>

            <button
              v-if="t.status !== 'RISOLTA'"
              @click="openResolveModal(t)"
              class="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold transition-colors shadow-xs"
            >
              Segna come Risolta
            </button>

            <button
              v-if="t.status === 'RISOLTA'"
              @click="updateStatus(t.id, 'IN_GESTIONE')"
              class="px-3 py-1.5 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-semibold transition-colors"
            >
              Riapri Segnalazione
            </button>
          </div>

          <button
            @click="deleteTicket(t.id)"
            class="text-xs text-slate-400 hover:text-red-600 p-1 transition-colors"
            title="Elimina segnalazione"
          >
            Elimina
          </button>
        </div>
      </div>
    </div>

    <!-- Modal for new ticket -->
    <SupportReportModal
      :is-open="isModalOpen"
      @close="isModalOpen = false"
      @created="onTicketCreated"
    />

    <!-- Coordinator Resolve Modal -->
    <div 
      v-if="resolvingTicket" 
      class="fixed inset-0 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center z-50 p-4"
    >
      <div class="bg-white rounded-2xl shadow-2xl border border-slate-200 max-w-lg w-full p-6 space-y-4">
        <div class="flex items-center justify-between border-b border-slate-100 pb-3">
          <h3 class="text-sm font-bold text-slate-900">
            Risolvi Segnalazione #{{ resolvingTicket.id }}
          </h3>
          <button @click="resolvingTicket = null" class="text-slate-400 hover:text-slate-600">✕</button>
        </div>

        <div>
          <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
            Note di Risoluzione e Riscontro per il Referente
          </label>
          <textarea
            v-model="resolveNotes"
            rows="4"
            placeholder="Descrivi l'intervento effettuato, le indicazioni metodologiche o la soluzione adottata..."
            class="w-full text-xs p-3 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue leading-relaxed"
          ></textarea>
        </div>

        <div class="flex items-center justify-end space-x-3 pt-2">
          <button
            @click="resolvingTicket = null"
            class="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-lg"
          >
            Annulla
          </button>
          <button
            @click="confirmResolveTicket"
            class="px-5 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg text-xs font-bold shadow-md"
          >
            Conferma e Risolvi
          </button>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../services/api'
import { useAuth } from '../stores/auth'
import { useBranding } from '../stores/branding'
import SupportReportModal from '../components/SupportReportModal.vue'

const route = useRoute()
const { isCoordinator } = useAuth()
const { branding } = useBranding()

const tickets = ref([])
const departments = ref([])
const loading = ref(true)

const filterStatus = ref('')
const filterCategory = ref('')
const filterDept = ref(null)

const isModalOpen = ref(false)
const resolvingTicket = ref(null)
const resolveNotes = ref('')

const openCount = computed(() => tickets.value.filter(t => t.status === 'APERTA').length)
const inProgressCount = computed(() => tickets.value.filter(t => t.status === 'IN_GESTIONE').length)
const resolvedCount = computed(() => tickets.value.filter(t => t.status === 'RISOLTA').length)

async function loadTickets() {
  loading.value = true
  try {
    const params = {}
    if (filterStatus.value) params.status = filterStatus.value
    if (filterCategory.value) params.category = filterCategory.value
    if (filterDept.value) params.department_id = filterDept.value

    const list = await api.getTickets(params)
    tickets.value = list
  } catch (err) {
    console.error('Errore caricamento segnalazioni:', err)
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  if (route.query.department_id) {
    const deptId = parseInt(route.query.department_id, 10)
    if (!isNaN(deptId)) {
      filterDept.value = deptId
    }
  }
  if (isCoordinator.value) {
    try {
      departments.value = await api.getDepartments()
    } catch (e) {
      console.error(e)
    }
  }
  await loadTickets()
})

watch(() => route.query.department_id, async (newVal) => {
  if (newVal) {
    const deptId = parseInt(newVal, 10)
    filterDept.value = isNaN(deptId) ? null : deptId
  } else {
    filterDept.value = null
  }
  await loadTickets()
})

function onTicketCreated() {
  loadTickets()
}

async function updateStatus(ticketId, newStatus) {
  try {
    await api.updateTicket(ticketId, { status: newStatus })
    await loadTickets()
  } catch (err) {
    alert(`Errore: ${err.message}`)
  }
}

function openResolveModal(ticket) {
  resolvingTicket.value = ticket
  resolveNotes.value = ''
}

async function confirmResolveTicket() {
  if (!resolvingTicket.value) return
  try {
    await api.updateTicket(resolvingTicket.value.id, {
      status: 'RISOLTA',
      resolution_notes: resolveNotes.value
    })
    resolvingTicket.value = null
    await loadTickets()
  } catch (err) {
    alert(`Errore nella risoluzione: ${err.message}`)
  }
}

async function deleteTicket(ticketId) {
  if (!confirm('Sei sicuro di voler eliminare questa segnalazione?')) return
  try {
    await api.deleteTicket(ticketId)
    await loadTickets()
  } catch (err) {
    alert(`Errore nell'eliminazione: ${err.message}`)
  }
}

function getStatusLabel(st) {
  switch (st) {
    case 'APERTA': return 'Aperta'
    case 'IN_GESTIONE': return 'In Gestione'
    case 'RISOLTA': return 'Risolta'
    default: return st
  }
}

function getStatusBadgeClass(st) {
  switch (st) {
    case 'APERTA': return 'bg-red-100 text-red-800 border border-red-300'
    case 'IN_GESTIONE': return 'bg-amber-100 text-amber-900 border border-amber-300'
    case 'RISOLTA': return 'bg-emerald-100 text-emerald-800 border border-emerald-300'
    default: return 'bg-slate-100 text-slate-700'
  }
}

function getCategoryLabel(cat) {
  switch (cat) {
    case 'TECNICO': return 'Problema Tecnico'
    case 'METODOLOGICO': return 'Quesito 5 Fasi'
    case 'ACCESSO': return 'Utenze / Accesso'
    default: return 'Altro'
  }
}

function formatDateTime(iso) {
  if (!iso) return '–'
  return new Date(iso).toLocaleDateString('it-IT', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}
</script>
