<template>
  <div class="w-full bg-white rounded-xl shadow-sm border border-slate-200 p-4 mb-6">
    <div class="flex items-center justify-between mb-3 pb-2 border-b border-slate-100">
      <div class="text-xs font-bold uppercase tracking-wider text-slate-500">
        Stato di Avanzamento del Ciclo (5 Fasi)
      </div>
      <div class="flex items-center space-x-2">
        <span class="text-xs font-semibold text-slate-600">Completamento Complessivo:</span>
        <span class="text-xs font-extrabold px-2 py-0.5 rounded-full" :class="progressBadgeClass">
          {{ progressPercentage }}%
        </span>
      </div>
    </div>

    <!-- Stepper Grid -->
    <div class="grid grid-cols-1 sm:grid-cols-5 gap-3">
      <button
        v-for="p in phasesData"
        :key="p.num"
        type="button"
        @click="$emit('select-phase', p.num)"
        class="text-left p-3 rounded-lg border transition-all relative overflow-hidden"
        :class="[
          selectedPhase === p.num ? 'ring-2 ring-italia-blue bg-italia-light/40 border-italia-blue' : 'hover:bg-slate-50 border-slate-200',
          getStatusBorderClass(p.status)
        ]"
      >
        <div class="flex items-center justify-between mb-1.5">
          <span 
            class="w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold"
            :class="getStatusBadgeClass(p.status)"
          >
            {{ p.num }}
          </span>
          <span 
            class="text-[10px] uppercase font-bold tracking-wider px-1.5 py-0.5 rounded"
            :class="getStatusTextClass(p.status)"
          >
            {{ getStatusLabel(p.status) }}
          </span>
        </div>
        <div class="text-xs font-bold text-slate-800 line-clamp-1 flex items-center justify-between">
          <span>{{ p.shortTitle }}</span>
          <span v-if="p.num === 1 && isServiceConfirmed" title="Prestazione Cristallizzata" class="text-xs">🔒</span>
        </div>
        <div class="text-[11px] text-slate-500 line-clamp-2 mt-0.5 leading-tight">
          {{ p.desc }}
        </div>
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  phases: {
    type: Array,
    default: () => []
  },
  progressPercentage: {
    type: Number,
    default: 0
  },
  selectedPhase: {
    type: Number,
    default: 1
  },
  isServiceConfirmed: {
    type: Boolean,
    default: false
  }
})

defineEmits(['select-phase'])

const phaseMeta = [
  { num: 1, shortTitle: "1. Scelta Prestazione", desc: "Selezione e motivazione del servizio oggetto di valutazione." },
  { num: 2, shortTitle: "2. Mapping Stakeholder", desc: "Identificazione attori, utenti diretti e portatori di interesse." },
  { num: 3, shortTitle: "3. Focus Group", desc: "Tavoli di lavoro, ascolto guidato ed evidenza criticità." },
  { num: 4, shortTitle: "4. Miglioramenti Criticità", desc: "Piano operativo delle azioni correttive e interventi." },
  { num: 5, shortTitle: "5. Customer Satisfaction", desc: "Rilevazione quantitativa/qualitativa della soddisfazione." }
]

const phasesData = computed(() => {
  return phaseMeta.map(meta => {
    const existing = props.phases.find(p => p.phase_number === meta.num)
    return {
      ...meta,
      status: existing ? existing.status : "NON_AVVIATA",
      content: existing ? existing.content : ""
    }
  })
})

const progressBadgeClass = computed(() => {
  if (props.progressPercentage === 100) return 'bg-emerald-100 text-emerald-800'
  if (props.progressPercentage > 0) return 'bg-amber-100 text-amber-800'
  return 'bg-slate-100 text-slate-600'
})

function getStatusLabel(status) {
  if (status === 'COMPLETATA') return 'Completata'
  if (status === 'IN_CORSO') return 'In corso'
  return 'Non avviata'
}

function getStatusBadgeClass(status) {
  if (status === 'COMPLETATA') return 'bg-emerald-600 text-white'
  if (status === 'IN_CORSO') return 'bg-amber-500 text-white'
  return 'bg-slate-300 text-slate-700'
}

function getStatusTextClass(status) {
  if (status === 'COMPLETATA') return 'bg-emerald-50 text-emerald-700'
  if (status === 'IN_CORSO') return 'bg-amber-50 text-amber-700'
  return 'bg-slate-100 text-slate-500'
}

function getStatusBorderClass(status) {
  if (status === 'COMPLETATA') return 'border-emerald-200'
  if (status === 'IN_CORSO') return 'border-amber-200'
  return 'border-slate-200'
}
</script>
