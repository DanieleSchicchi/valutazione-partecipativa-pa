<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
    
    <!-- Top Banner & Campaign Info -->
    <div class="bg-gradient-to-r from-italia-dark via-italia-darker to-slate-900 rounded-2xl p-6 text-white shadow-lg flex flex-col md:flex-row md:items-center md:justify-between gap-4">
      <div>
        <div class="flex items-center space-x-2 text-xs uppercase tracking-wider text-brand-accent font-bold">
          <span>{{ branding.org_subtitle || 'Struttura di Coordinamento' }}</span>
          <span>•</span>
          <span>{{ branding.org_name }}</span>
        </div>
        <h2 class="text-2xl font-black mt-1">Cruscotto Generale di Monitoraggio</h2>
        <p class="text-xs text-slate-300 mt-1 max-w-2xl">
          Supervisione integrata delle 5 fasi di valutazione partecipativa per le {{ summary.total_departments ?? evaluations.length }} strutture partecipanti.
        </p>
      </div>

      <!-- Campaign Selector & Action Buttons -->
      <div class="flex flex-wrap items-center gap-2.5 self-start md:self-center">
        <!-- Campaign Selector -->
        <div class="flex items-center space-x-1.5 bg-white/10 px-3 py-1.5 rounded-lg border border-white/20">
          <label class="text-[11px] font-bold text-slate-200">Annualità:</label>
          <select
            v-model="selectedCampaignId"
            @change="onCampaignChange"
            class="text-xs font-bold bg-slate-800 text-white border border-white/30 rounded px-2 py-1 focus:outline-none focus:ring-1 focus:ring-brand-accent"
          >
            <option v-for="c in campaigns" :key="c.id" :value="c.id">
              {{ c.year }} {{ c.is_active ? '(In corso)' : '(Archivio)' }}
            </option>
          </select>
        </div>

        <!-- Launch New Annual Campaign Button -->
        <button
          @click="openNewCampaignModal"
          title="Avvia una nuova annualità e inizializza le 5 fasi per tutte le strutture"
          class="px-3.5 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg text-xs font-bold transition-colors flex items-center space-x-1.5 shadow-md cursor-pointer"
        >
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
          </svg>
          <span>Nuova Annualità</span>
        </button>

        <button
          @click="openActivityModal"
          class="px-3.5 py-2 bg-white/10 hover:bg-white/20 text-white rounded-lg text-xs font-bold transition-colors flex items-center space-x-1.5 backdrop-blur-sm cursor-pointer"
        >
          <svg class="w-4 h-4 text-brand-accent" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/>
          </svg>
          <span>Registro Attività</span>
        </button>

        <button
          @click="handleExportCsv"
          class="px-3.5 py-2 bg-brand-accent hover:bg-amber-400 text-slate-900 rounded-lg text-xs font-extrabold transition-colors flex items-center space-x-1.5 shadow-md cursor-pointer"
        >
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/>
          </svg>
          <span>Esporta CSV</span>
        </button>
      </div>
    </div>

    <!-- Suspended Campaign Banner if suspended -->
    <div v-if="isSuspendedCampaign" class="p-3.5 bg-amber-50 border border-amber-300 rounded-xl flex items-center justify-between gap-3 text-amber-900 text-xs shadow-sm">
      <div class="flex items-center space-x-3">
        <span class="text-lg">⏸️</span>
        <div>
          <span class="font-bold">Annualità {{ currentCampaign?.year }} in Sospensione Temporanea:</span> 
          Le {{ summary.total_departments ?? evaluations.length }} strutture sono attualmente congelate in sola lettura.
        </div>
      </div>
      <router-link
        to="/controllo-cicli"
        class="px-3 py-1.5 rounded-lg bg-amber-600 hover:bg-amber-700 text-white font-bold text-xs transition-colors shrink-0 shadow-2xs"
      >
        Gestisci Sospensione →
      </router-link>
    </div>

    <!-- Archive alert banner if reviewing past year -->
    <div v-else-if="isArchivedCampaign" class="p-3.5 bg-amber-50 border border-amber-300 rounded-xl flex items-center space-x-3 text-amber-900 text-xs shadow-sm">
      <span class="text-lg">📁</span>
      <div>
        <span class="font-bold">Consultazione Archivio Storico Annualità {{ currentCampaign?.year }}:</span> 
        Stai visualizzando il consuntivo consolidato delle valutazioni chiuse e trasmesse negli anni passati.
      </div>
    </div>

    <!-- Stat KPI Cards -->
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      <div class="bg-white rounded-xl p-5 border border-slate-200 shadow-sm flex items-center space-x-4">
        <div class="w-12 h-12 rounded-lg bg-italia-light text-italia-dark flex items-center justify-center font-bold text-xl">
          🏛️
        </div>
        <div>
          <div class="text-xs uppercase font-bold text-slate-400 tracking-wider">Dipartimenti Totali</div>
          <div class="text-2xl font-black text-slate-800">{{ summary.total_departments ?? evaluations.length }}</div>
          <div class="text-[11px] text-slate-500">Nel perimetro dell'annualità</div>
        </div>
      </div>

      <div class="bg-white rounded-xl p-5 border border-slate-200 shadow-sm flex items-center space-x-4">
        <div class="w-12 h-12 rounded-lg bg-emerald-50 text-emerald-700 flex items-center justify-center font-bold text-xl">
          🎯
        </div>
        <div>
          <div class="text-xs uppercase font-bold text-slate-400 tracking-wider">Prestazioni Definite</div>
          <div class="text-2xl font-black text-slate-800">{{ definedServicesCount }} / {{ summary.total_departments ?? evaluations.length }}</div>
          <div class="text-[11px] text-emerald-600 font-semibold">{{ percentDefined }}% dei dipartimenti attivi</div>
        </div>
      </div>

      <div class="bg-white rounded-xl p-5 border border-slate-200 shadow-sm flex items-center space-x-4">
        <div class="w-12 h-12 rounded-lg bg-amber-50 text-amber-700 flex items-center justify-center font-bold text-xl">
          📑
        </div>
        <div>
          <div class="text-xs uppercase font-bold text-slate-400 tracking-wider">Relazioni Trasmesse</div>
          <div class="text-2xl font-black text-slate-800">{{ submittedCount }} <span class="text-sm font-normal text-slate-400">/ {{ summary.total_departments ?? evaluations.length }}</span></div>
          <div class="text-[11px] text-slate-500">Pratiche formalmente concluse</div>
        </div>
      </div>

      <div class="bg-white rounded-xl p-5 border border-slate-200 shadow-sm flex items-center space-x-4">
        <div class="w-12 h-12 rounded-lg bg-blue-50 text-italia-blue flex items-center justify-center font-bold text-xl">
          📊
        </div>
        <div class="flex-1">
          <div class="text-xs uppercase font-bold text-slate-400 tracking-wider">Progresso Complessivo</div>
          <div class="text-2xl font-black text-slate-800">{{ summary.average_progress || 0 }}%</div>
          <div class="w-full bg-slate-100 h-2 rounded-full mt-1.5 overflow-hidden">
            <div 
              class="h-full bg-gradient-to-r from-italia-blue to-emerald-500 rounded-full transition-all duration-500"
              :style="{ width: `${summary.average_progress || 0}%` }"
            ></div>
          </div>
        </div>
      </div>
    </div>

    <!-- Filter and Search Bar -->
    <div class="bg-white rounded-xl p-4 border border-slate-200 shadow-sm flex flex-col md:flex-row items-center justify-between gap-3">
      <div class="flex flex-col sm:flex-row items-center space-y-2 sm:space-y-0 sm:space-x-3 w-full md:w-auto">
        <!-- Search input -->
        <div class="relative w-full sm:w-80">
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Cerca per nome dipartimento o prestazione..."
            class="w-full pl-9 pr-4 py-2 text-xs border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-italia-blue focus:border-italia-blue"
          />
          <svg class="w-4 h-4 text-slate-400 absolute left-3 top-2.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
          </svg>
        </div>

        <!-- Status filter -->
        <select
          v-model="statusFilter"
          class="w-full sm:w-auto text-xs border border-slate-300 rounded-lg px-3 py-2 bg-white text-slate-700 focus:outline-none focus:ring-2 focus:ring-italia-blue"
        >
          <option value="">Tutti gli stati</option>
          <option value="NON_AVVIATA">Non avviata</option>
          <option value="IN_CORSO">In corso</option>
          <option value="COMPLETATA">Completata</option>
          <option value="TRASMESSO">Trasmessa / Chiusa</option>
        </select>

        <!-- Open tickets only filter -->
        <label class="flex items-center space-x-2 text-xs text-slate-600 cursor-pointer select-none">
          <input 
            v-model="onlyWithTickets" 
            type="checkbox" 
            class="rounded text-italia-blue focus:ring-italia-blue h-4 w-4"
          />
          <span>Solo con segnalazioni aperte</span>
        </label>
      </div>

      <div class="text-xs text-slate-500 font-semibold self-end md:self-center">
        Visualizzati: {{ filteredEvaluations.length }} di {{ evaluations.length }} dipartimenti
      </div>
    </div>

    <!-- Matrix Table: Departments x 5 Phases -->
    <div class="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
      <div class="px-6 py-4 border-b border-slate-200 bg-slate-50 flex items-center justify-between">
        <div>
          <h3 class="text-sm font-bold text-slate-800">
            Matrice di Monitoraggio: Dipartimenti x 5 Fasi (Annualità {{ currentCampaign?.year }})
          </h3>
          <p class="text-xs text-slate-500">
            Fase 1: Prestazione | Fase 2: Stakeholder | Fase 3: Focus Group | Fase 4: Miglioramenti | Fase 5: Customer Sat.
          </p>
        </div>
        <!-- Legend -->
        <div class="hidden lg:flex items-center space-x-3 text-[11px] font-semibold text-slate-500">
          <span class="flex items-center space-x-1">
            <span class="w-2.5 h-2.5 rounded-full bg-slate-300"></span>
            <span>Non avviata</span>
          </span>
          <span class="flex items-center space-x-1">
            <span class="w-2.5 h-2.5 rounded-full bg-amber-500"></span>
            <span>In corso</span>
          </span>
          <span class="flex items-center space-x-1">
            <span class="w-2.5 h-2.5 rounded-full bg-emerald-600"></span>
            <span>Completata / Trasmessa</span>
          </span>
        </div>
      </div>

      <div class="overflow-x-auto">
        <table class="w-full text-left border-collapse">
          <thead>
            <tr class="bg-slate-100/75 border-b border-slate-200 text-[11px] uppercase tracking-wider font-extrabold text-slate-600">
              <th class="py-3 px-4 w-12 text-center">Cod.</th>
              <th class="py-3 px-4 min-w-[220px]">Dipartimento</th>
              <th class="py-3 px-4 min-w-[200px]">Prestazione Erogata</th>
              <th class="py-3 px-2 text-center w-20">Fase 1</th>
              <th class="py-3 px-2 text-center w-20">Fase 2</th>
              <th class="py-3 px-2 text-center w-20">Fase 3</th>
              <th class="py-3 px-2 text-center w-20">Fase 4</th>
              <th class="py-3 px-2 text-center w-20">Fase 5</th>
              <th class="py-3 px-4 text-center w-28">Stato & Progresso</th>
              <th class="py-3 px-4 text-center w-24">Segnalazioni</th>
              <th class="py-3 px-4 text-right min-w-[150px]">Azioni</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100 text-xs">
            <tr v-if="evaluations.length === 0">
              <td colspan="11" class="py-12 px-6 text-center">
                <div class="max-w-md mx-auto space-y-3">
                  <div class="text-3xl">🏛️</div>
                  <div class="text-sm font-bold text-slate-800">
                    Nessuna struttura ancora associata all'annualità {{ currentCampaign?.year || '' }}
                  </div>
                  <p class="text-xs text-slate-500 leading-relaxed">
                    Per iniziare il monitoraggio, censisci le strutture dell'Ente (manualmente o tramite file CSV) e associale all'annualità in corso, poi registra i relativi referenti.
                  </p>
                  <div class="flex items-center justify-center gap-2.5 pt-1">
                    <router-link
                      to="/strutture"
                      class="px-4 py-2 rounded-lg bg-italia-blue hover:bg-italia-dark text-white text-xs font-bold shadow-sm transition-colors"
                    >
                      Gestione Strutture &amp; CSV →
                    </router-link>
                    <router-link
                      to="/referenti"
                      class="px-4 py-2 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-bold border border-slate-300 transition-colors"
                    >
                      Anagrafica Referenti
                    </router-link>
                  </div>
                </div>
              </td>
            </tr>
            <tr v-else-if="filteredEvaluations.length === 0">
              <td colspan="11" class="py-8 px-6 text-center text-slate-500 text-xs">
                Nessuna struttura corrisponde ai criteri di ricerca o ai filtri selezionati.
              </td>
            </tr>
            <tr 
              v-for="ev in filteredEvaluations" 
              :key="ev.id"
              class="hover:bg-slate-50/80 transition-colors"
            >
              <!-- Code -->
              <td class="py-3.5 px-4 text-center font-bold text-slate-500">
                <span class="bg-slate-100 px-1.5 py-0.5 rounded text-[10px] font-mono border border-slate-200">
                  {{ ev.department_code }}
                </span>
              </td>

              <!-- Department Name -->
              <td class="py-3.5 px-4">
                <div class="font-bold text-slate-800 leading-snug">
                  {{ ev.department_name }}
                </div>
                <div class="text-[11px] text-slate-400 mt-0.5 flex items-center space-x-1.5">
                  <span>Agg: {{ formatDate(ev.updated_at) }}</span>
                  <span v-if="ev.is_submitted" class="text-emerald-700 font-bold">• Inviata</span>
                </div>
              </td>

              <!-- Service Name -->
              <td class="py-3.5 px-4">
                <div v-if="ev.service_name" class="font-semibold text-italia-dark leading-snug">
                  {{ ev.service_name }}
                </div>
                <div v-else class="text-slate-400 italic">
                  Non ancora individuata
                </div>
              </td>

              <!-- Phases 1..5 Semaphores -->
              <td v-for="pNum in [1, 2, 3, 4, 5]" :key="pNum" class="py-3.5 px-2 text-center">
                <span 
                  class="inline-flex items-center justify-center w-7 h-7 rounded-full text-xs font-bold shadow-sm"
                  :class="getPhaseBadgeClass(ev.phases_status[pNum])"
                  :title="`Fase ${pNum}: ${getPhaseStatusTitle(ev.phases_status[pNum])}`"
                >
                  <span v-if="ev.phases_status[pNum] === 'COMPLETATA'">✓</span>
                  <span v-else-if="ev.phases_status[pNum] === 'IN_CORSO'">•</span>
                  <span v-else>–</span>
                </span>
              </td>

              <!-- Progress bar & Status -->
              <td class="py-3.5 px-4 text-center">
                <div class="flex items-center justify-center space-x-1">
                  <span 
                    v-if="ev.is_submitted || ev.status === 'TRASMESSO'"
                    class="text-[10px] font-extrabold uppercase px-2 py-0.5 rounded bg-emerald-600 text-white"
                  >
                    ✓ Trasmessa
                  </span>
                  <span v-else class="font-black text-slate-800 text-xs">
                    {{ ev.progress_percentage }}%
                  </span>
                </div>
                <div class="w-full bg-slate-200 h-1.5 rounded-full mt-1.5 overflow-hidden">
                  <div 
                    class="h-full rounded-full transition-all"
                    :class="(ev.is_submitted || ev.status === 'TRASMESSO') ? 'bg-emerald-600' : (ev.progress_percentage === 100 ? 'bg-emerald-500' : 'bg-italia-blue')"
                    :style="{ width: `${ev.progress_percentage}%` }"
                  ></div>
                </div>
              </td>

              <!-- Segnalazioni badge -->
              <td class="py-3.5 px-4 text-center">
                <router-link
                  :to="`/segnalazioni?department_id=${ev.department_id}`"
                  :title="ev.open_tickets_count > 0 ? `${ev.open_tickets_count} segnalazioni aperte/in gestione (clicca per gestire)` : 'Nessuna segnalazione aperta (clicca per visualizzare lo storico)'"
                  class="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-[11px] font-bold transition-colors"
                  :class="ev.open_tickets_count > 0 ? 'bg-red-100 text-red-800 border border-red-300 hover:bg-red-200' : 'bg-slate-100 text-slate-600 hover:bg-slate-200'"
                >
                  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/>
                  </svg>
                  <span>{{ ev.open_tickets_count || 0 }}</span>
                </router-link>
              </td>

              <!-- Action buttons -->
              <td class="py-3.5 px-4 text-right space-x-1.5 whitespace-nowrap">
                <button
                  @click="handleDownloadPdf(ev)"
                  :disabled="downloadingPdfId === ev.id"
                  title="Scarica la Scheda Ufficiale in formato PDF (Relazione Finale e Sintesi Consolidata)"
                  class="inline-flex items-center space-x-1 px-2.5 py-1.5 rounded-md text-xs font-bold transition-colors shadow-sm cursor-pointer disabled:opacity-50"
                  :class="ev.is_submitted ? 'bg-emerald-50 hover:bg-emerald-100 text-emerald-800 border border-emerald-300' : 'bg-slate-100 hover:bg-slate-200 text-slate-700 border border-slate-300'"
                >
                  <svg class="w-3.5 h-3.5" :class="ev.is_submitted ? 'text-emerald-600' : 'text-slate-600'" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/>
                  </svg>
                  <span>{{ downloadingPdfId === ev.id ? 'PDF...' : 'Scheda PDF' }}</span>
                </button>

                <router-link
                  :to="`/dipartimento/${ev.id}`"
                  class="inline-flex items-center space-x-1 px-3 py-1.5 bg-italia-blue hover:bg-italia-dark text-white rounded-md text-xs font-bold transition-colors shadow-sm"
                >
                  <span>Dettaglio</span>
                  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"/>
                  </svg>
                </router-link>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Notes Modal -->
    <CoordinationNotesModal
      :is-open="isNotesModalOpen"
      :evaluation-id="selectedEvaluation?.id"
      :department-name="selectedEvaluation?.department_name"
      :notes="activeNotes"
      @close="isNotesModalOpen = false"
      @note-added="onNoteAdded"
      @note-updated="onNoteUpdated"
    />

    <!-- Activity Feed Modal -->
    <ActivityFeedModal
      :is-open="isActivityModalOpen"
      :activities="activities"
      @close="isActivityModalOpen = false"
    />

    <!-- New Annual Campaign Wizard Modal -->
    <NewCampaignWizardModal
      :is-open="isNewCampaignModalOpen"
      :max-existing-year="maxExistingYear"
      :campaigns="campaigns"
      @close="isNewCampaignModalOpen = false"
      @campaign-created="onCampaignCreatedFromWizard"
    />

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../services/api'
import { useBranding } from '../stores/branding'
import CoordinationNotesModal from '../components/CoordinationNotesModal.vue'
import ActivityFeedModal from '../components/ActivityFeedModal.vue'
import NewCampaignWizardModal from '../components/NewCampaignWizardModal.vue'

const route = useRoute()
const { branding } = useBranding()

const campaigns = ref([])
const selectedCampaignId = ref(null)

const evaluations = ref([])
const summary = ref({})
const activities = ref([])
const searchQuery = ref('')
const statusFilter = ref('')
const onlyWithTickets = ref(false)

const isNotesModalOpen = ref(false)
const selectedEvaluation = ref(null)
const activeNotes = ref([])

const isActivityModalOpen = ref(false)

const currentCampaign = computed(() => {
  if (!campaigns.value.length || !selectedCampaignId.value) return null
  return campaigns.value.find(c => c.id === selectedCampaignId.value)
})

const isSuspendedCampaign = computed(() => {
  return currentCampaign.value && currentCampaign.value.is_suspended === true
})

const isArchivedCampaign = computed(() => {
  return currentCampaign.value && currentCampaign.value.is_active === false
})

onMounted(async () => {
  await loadCampaigns()
  await loadData()
})

async function loadCampaigns() {
  try {
    const list = await api.getCampaigns()
    campaigns.value = list
    const queryCampId = route.query.campaign_id ? parseInt(route.query.campaign_id, 10) : null
    if (queryCampId && list.some(c => c.id === queryCampId)) {
      selectedCampaignId.value = queryCampId
      return
    }
    const active = list.find(c => c.is_active)
    if (active) {
      selectedCampaignId.value = active.id
    } else if (list.length > 0) {
      selectedCampaignId.value = list[0].id
    }
  } catch (err) {
    console.error(err)
  }
}

async function loadData() {
  try {
    const [evals, summ] = await Promise.all([
      api.getEvaluations(selectedCampaignId.value),
      api.getSummary(selectedCampaignId.value)
    ])
    evaluations.value = evals
    summary.value = summ
  } catch (err) {
    console.error('Errore caricamento dati:', err)
  }
}

async function onCampaignChange() {
  await loadData()
}

const definedServicesCount = computed(() => {
  return evaluations.value.filter(e => e.service_name && e.service_name.trim().length > 0).length
})

const submittedCount = computed(() => {
  return evaluations.value.filter(e => e.is_submitted || e.status === 'TRASMESSO').length
})

const percentDefined = computed(() => {
  if (!evaluations.value.length) return 0
  return Math.round((definedServicesCount.value / evaluations.value.length) * 100)
})

const filteredEvaluations = computed(() => {
  return evaluations.value.filter(ev => {
    // Search
    if (searchQuery.value) {
      const q = searchQuery.value.toLowerCase()
      const matchName = ev.department_name.toLowerCase().includes(q)
      const matchService = (ev.service_name || '').toLowerCase().includes(q)
      const matchCode = ev.department_code.toLowerCase().includes(q)
      if (!matchName && !matchService && !matchCode) return false
    }

    // Status
    if (statusFilter.value) {
      if (statusFilter.value === 'TRASMESSO') {
        if (!ev.is_submitted && ev.status !== 'TRASMESSO') return false
      } else if (ev.status !== statusFilter.value) {
        return false
      }
    }

    // Open tickets only
    if (onlyWithTickets.value && (ev.open_tickets_count || 0) === 0) {
      return false
    }

    return true
  })
})

function getPhaseBadgeClass(status) {
  if (status === 'COMPLETATA') return 'bg-emerald-600 text-white'
  if (status === 'IN_CORSO') return 'bg-amber-500 text-white animate-pulse'
  return 'bg-slate-200 text-slate-500'
}

function getPhaseStatusTitle(status) {
  if (status === 'COMPLETATA') return 'Completata'
  if (status === 'IN_CORSO') return 'In corso'
  return 'Non avviata'
}

function formatDate(isoString) {
  if (!isoString) return '–'
  const d = new Date(isoString)
  return d.toLocaleDateString('it-IT', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' })
}

const downloadingPdfId = ref(null)

async function handleDownloadPdf(ev) {
  downloadingPdfId.value = ev.id
  try {
    const year = currentCampaign.value?.year || new Date().getFullYear()
    await api.downloadEvaluationPdf(ev.id, ev.department_code || 'STRUTTURA', year)
  } catch (err) {
    alert(err.message)
  } finally {
    downloadingPdfId.value = null
  }
}

async function handleExportCsv() {
  try {
    await api.downloadCsv(selectedCampaignId.value)
  } catch (err) {
    alert(err.message)
  }
}

async function openNotesFor(ev) {
  selectedEvaluation.value = ev
  try {
    activeNotes.value = await api.getNotes(ev.id)
    isNotesModalOpen.value = true
  } catch (err) {
    alert(err.message)
  }
}

function onNoteAdded(newNote) {
  activeNotes.value.unshift(newNote)
  if (selectedEvaluation.value) {
    selectedEvaluation.value.unresolved_notes_count += 1
  }
}

function onNoteUpdated(updatedNote) {
  const idx = activeNotes.value.findIndex(n => n.id === updatedNote.id)
  if (idx !== -1) {
    activeNotes.value[idx] = updatedNote
  }
  if (selectedEvaluation.value) {
    selectedEvaluation.value.unresolved_notes_count = activeNotes.value.filter(n => !n.is_resolved).length
  }
}

async function openActivityModal() {
  try {
    activities.value = await api.getActivities(50)
    isActivityModalOpen.value = true
  } catch (err) {
    alert(err.message)
  }
}

const isNewCampaignModalOpen = ref(false)
const newCampaignYear = ref(2027)
const newCampaignInheritDepartments = ref(true)
const creatingCampaign = ref(false)
const newCampaignError = ref('')

const maxExistingYear = computed(() => {
  const existingYears = campaigns.value.map(c => c.year)
  return existingYears.length > 0 ? Math.max(...existingYears) : new Date().getFullYear()
})

function openNewCampaignModal() {
  isNewCampaignModalOpen.value = true
}

async function onCampaignCreatedFromWizard(res) {
  isNewCampaignModalOpen.value = false
  await loadCampaigns()
  selectedCampaignId.value = res.id
  await loadData()
}
</script>
