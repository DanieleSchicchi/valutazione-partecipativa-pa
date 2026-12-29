<template>
  <div class="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
    <!-- Header -->
    <div class="bg-white p-6 rounded-2xl shadow-sm border border-slate-200">
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div class="flex items-center space-x-2 text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">
            <span>{{ branding.org_name }}</span>
            <span>•</span>
            <span>Manutenzione Evolutiva &amp; Qualità</span>
          </div>
          <h2 class="text-2xl font-black text-italia-dark tracking-tight flex items-center gap-2.5">
            <span>🐛 Segnalazione Bug Tecnici della Piattaforma</span>
          </h2>
          <p class="text-sm text-slate-600 mt-1 max-w-3xl">
            Canale dedicato esclusivamente alla segnalazione di malfunzionamenti software, anomalie grafiche o errori di sistema della piattaforma web.
            <span v-if="isCoordinator" class="text-slate-500">
              (Per l'assistenza operativa e i quesiti dei dipartimenti utilizza la sezione <strong>Segnalazioni &amp; Helpdesk</strong>).
            </span>
          </p>
        </div>

        <button
          @click="openNewBugForm"
          class="px-4 py-2.5 rounded-xl bg-slate-900 hover:bg-italia-dark text-white text-xs font-bold shadow-md transition-all flex items-center space-x-2 shrink-0 cursor-pointer"
        >
          <span>+ Segnala un Bug</span>
        </button>
      </div>
    </div>

    <!-- New Bug Form (Collapsible / Inline Card) -->
    <div v-if="showForm" class="bg-white rounded-2xl border border-slate-300 shadow-md overflow-hidden">
      <div class="px-6 py-4 bg-slate-900 text-white flex items-center justify-between">
        <div>
          <h3 class="text-sm font-bold flex items-center gap-2">
            <span>🐞</span>
            <span>Nuova Segnalazione di Bug Software</span>
          </h3>
          <p class="text-[11px] text-slate-300">Descrivi il comportamento anomalo riscontrato per consentire la risoluzione tecnica.</p>
        </div>
        <button @click="showForm = false" class="text-slate-300 hover:text-white p-1">✕</button>
      </div>

      <form @submit.prevent="submitBug" class="p-6 space-y-4">
        <div v-if="errorMsg" class="p-3 bg-red-50 border border-red-200 text-red-800 text-xs rounded-lg">
          {{ errorMsg }}
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div class="sm:col-span-2">
            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
              Titolo del Bug *
            </label>
            <input
              v-model="form.title"
              type="text"
              required
              placeholder="es. Errore nel filtro annualità o pulsante non cliccabile"
              class="w-full text-xs px-3 py-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue"
            />
          </div>

          <div>
            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
              Gravità *
            </label>
            <select
              v-model="form.severity"
              class="w-full text-xs px-3 py-2.5 rounded-lg border border-slate-300 bg-white focus:outline-none focus:ring-2 focus:ring-italia-blue"
            >
              <option value="BASSA">Bassa (anomalia estetica)</option>
              <option value="MEDIA">Media (disfunzione parziale)</option>
              <option value="ALTA">Alta (funzionalità compromessa)</option>
              <option value="CRITICA">Critica (blocco sistema)</option>
            </select>
          </div>
        </div>

        <div>
          <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
            Schermata / Sezione Interessata
          </label>
          <input
            v-model="form.page_url"
            type="text"
            placeholder="es. /comunicazioni, Wizard Nuova Annualità, Matrice Monitoraggio..."
            class="w-full text-xs px-3 py-2 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue"
          />
        </div>

        <div>
          <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
            Descrizione Tecnica &amp; Passi per Riprodurre il Bug *
          </label>
          <textarea
            v-model="form.description"
            required
            rows="4"
            placeholder="Indica cosa stavi facendo, cosa ti aspettavi accadesse e cosa è invece successo..."
            class="w-full text-xs p-3 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue leading-relaxed"
          ></textarea>
        </div>

        <div class="flex items-center justify-end space-x-3 pt-3 border-t border-slate-100">
          <button
            type="button"
            @click="showForm = false"
            class="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-lg"
          >
            Annulla
          </button>
          <button
            type="submit"
            :disabled="submitting"
            class="px-5 py-2 bg-slate-900 hover:bg-italia-dark text-white rounded-lg text-xs font-bold shadow-md disabled:opacity-50 cursor-pointer"
          >
            {{ submitting ? 'Invio in corso...' : 'Invia Segnalazione Bug' }}
          </button>
        </div>
      </form>
    </div>

    <!-- Success Alert -->
    <div v-if="successMsg" class="p-4 bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-semibold rounded-xl flex items-center justify-between">
      <span>✅ {{ successMsg }}</span>
      <button @click="successMsg = ''" class="text-emerald-600 font-bold">✕</button>
    </div>

    <!-- Filter Bar -->
    <div class="bg-white p-4 rounded-xl shadow-sm border border-slate-200 flex items-center justify-between gap-3">
      <div class="flex items-center gap-3">
        <select
          v-model="filterStatus"
          @change="loadBugs"
          class="text-xs px-3 py-2 rounded-lg border border-slate-300 bg-white focus:outline-none focus:ring-2 focus:ring-italia-blue"
        >
          <option value="">Tutti gli stati ({{ bugs.length }})</option>
          <option value="SEGNALATO">Segnalati</option>
          <option value="IN_ANALISI">In Analisi</option>
          <option value="RISOLTO">Risolti</option>
        </select>
      </div>
      <button @click="loadBugs" class="text-xs font-semibold text-slate-500 hover:text-italia-blue cursor-pointer">
        ↻ Aggiorna elenco
      </button>
    </div>

    <!-- Bug List -->
    <div v-if="loading" class="text-center py-12 bg-white rounded-2xl border border-slate-200 text-xs text-slate-500">
      Caricamento segnalazioni bug...
    </div>

    <div v-else-if="bugs.length === 0" class="text-center py-14 bg-white rounded-2xl border border-slate-200 space-y-2">
      <div class="text-3xl">🐞</div>
      <div class="text-sm font-bold text-slate-800">Nessun bug segnalato</div>
      <p class="text-xs text-slate-500">Non risultano segnalazioni tecniche registrate per i filtri correnti.</p>
    </div>

    <div v-else class="space-y-3">
      <div
        v-for="b in bugs"
        :key="b.id"
        class="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs space-y-3"
      >
        <div class="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-2.5">
          <div class="flex flex-wrap items-center gap-2">
            <span class="text-xs font-mono font-bold px-2 py-0.5 rounded bg-slate-100 text-slate-700">BUG-#{{ b.id }}</span>
            <span class="text-[10px] font-extrabold uppercase px-2 py-0.5 rounded" :class="getStatusClass(b.status)">
              {{ getStatusLabel(b.status) }}
            </span>
            <span class="text-[10px] font-bold uppercase px-2 py-0.5 rounded" :class="getSeverityClass(b.severity)">
              Gravità: {{ b.severity }}
            </span>
            <span v-if="b.page_url" class="text-[10px] font-mono text-slate-500 bg-slate-50 px-2 py-0.5 rounded border border-slate-200">
              {{ b.page_url }}
            </span>
          </div>
          <span class="text-[11px] text-slate-400">{{ formatDateTime(b.created_at) }}</span>
        </div>

        <div>
          <h4 class="text-sm font-bold text-slate-900">{{ b.title }}</h4>
          <p class="text-xs text-slate-700 whitespace-pre-wrap mt-1 bg-slate-50 p-3 rounded-xl border border-slate-200">{{ b.description }}</p>
        </div>

        <div class="flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-500">
          <span>Segnalato da: <strong>{{ b.user_name }}</strong> ({{ b.user_role }})</span>
          <span v-if="b.browser_info" class="truncate max-w-xs font-mono text-[10px] text-slate-400">{{ b.browser_info }}</span>
        </div>

        <div v-if="b.developer_notes" class="p-3 bg-emerald-50 border border-emerald-200 rounded-xl text-xs text-emerald-900">
          <strong>Note Tecniche:</strong> {{ b.developer_notes }}
        </div>

        <div v-if="isCoordinator" class="pt-2 border-t border-slate-100 flex flex-wrap items-center justify-between gap-2">
          <div class="flex items-center gap-2">
            <button
              v-if="b.status === 'SEGNALATO'"
              @click="updateBugStatus(b.id, 'IN_ANALISI')"
              class="px-3 py-1 rounded-lg bg-amber-50 hover:bg-amber-100 text-amber-900 border border-amber-300 text-xs font-bold cursor-pointer"
            >
              Prendi in Analisi
            </button>
            <button
              v-if="b.status !== 'RISOLTO'"
              @click="resolveBug(b)"
              class="px-3 py-1 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold cursor-pointer"
            >
              Segna come Risolto
            </button>
          </div>
          <button
            @click="deleteBug(b.id)"
            class="text-xs text-slate-400 hover:text-red-600 cursor-pointer"
          >
            Elimina
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../services/api'
import { useAuth } from '../stores/auth'
import { useBranding } from '../stores/branding'

const { isCoordinator } = useAuth()
const { branding } = useBranding()

const bugs = ref([])
const loading = ref(false)
const submitting = ref(false)
const showForm = ref(true)
const filterStatus = ref('')
const successMsg = ref('')
const errorMsg = ref('')

const form = ref({
  title: '',
  severity: 'MEDIA',
  page_url: '',
  description: '',
  browser_info: navigator.userAgent
})

function openNewBugForm() {
  showForm.value = true
  errorMsg.value = ''
}

async function loadBugs() {
  loading.value = true
  try {
    const params = {}
    if (filterStatus.value) params.status = filterStatus.value
    bugs.value = await api.getBugReports(params)
  } catch (err) {
    console.error(err)
  } finally {
    loading.value = false
  }
}

async function submitBug() {
  submitting.value = true
  errorMsg.value = ''
  successMsg.value = ''
  try {
    const created = await api.createBugReport(form.value)
    successMsg.value = `Bug #${created.id} registrato con successo. Grazie per la segnalazione.`
    form.value = {
      title: '',
      severity: 'MEDIA',
      page_url: '',
      description: '',
      browser_info: navigator.userAgent
    }
    showForm.value = false
    await loadBugs()
  } catch (err) {
    errorMsg.value = err.message || 'Errore durante la registrazione del bug'
  } finally {
    submitting.value = false
  }
}

async function updateBugStatus(id, status) {
  try {
    await api.updateBugReport(id, { status })
    await loadBugs()
  } catch (err) {
    alert(err.message)
  }
}

async function resolveBug(bug) {
  const note = prompt('Inserisci eventuali note tecniche di risoluzione (facoltativo):', bug.developer_notes || '')
  if (note === null) return
  try {
    await api.updateBugReport(bug.id, { status: 'RISOLTO', developer_notes: note })
    await loadBugs()
  } catch (err) {
    alert(err.message)
  }
}

async function deleteBug(id) {
  if (!confirm('Eliminare questa segnalazione di bug?')) return
  try {
    await api.deleteBugReport(id)
    await loadBugs()
  } catch (err) {
    alert(err.message)
  }
}

function getStatusLabel(st) {
  if (st === 'SEGNALATO') return 'Segnalato'
  if (st === 'IN_ANALISI') return 'In Analisi'
  if (st === 'RISOLTO') return 'Risolto'
  return st
}

function getStatusClass(st) {
  if (st === 'SEGNALATO') return 'bg-red-100 text-red-800 border border-red-300'
  if (st === 'IN_ANALISI') return 'bg-amber-100 text-amber-900 border border-amber-300'
  if (st === 'RISOLTO') return 'bg-emerald-100 text-emerald-800 border border-emerald-300'
  return 'bg-slate-100 text-slate-700'
}

function getSeverityClass(sev) {
  if (sev === 'CRITICA') return 'bg-rose-100 text-rose-900 border border-rose-300'
  if (sev === 'ALTA') return 'bg-orange-100 text-orange-900 border border-orange-300'
  if (sev === 'MEDIA') return 'bg-blue-50 text-blue-800 border border-blue-200'
  return 'bg-slate-100 text-slate-600 border border-slate-200'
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

onMounted(() => {
  loadBugs()
})
</script>
