<template>
  <div v-if="isOpen" class="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-sm flex items-center justify-end">
    <div class="bg-white shadow-2xl w-full max-w-md h-full flex flex-col overflow-hidden animate-in slide-in-from-right duration-200">
      
      <!-- Drawer Header -->
      <div class="bg-italia-dark px-6 py-4 flex items-center justify-between text-white">
        <div class="flex items-center space-x-2.5">
          <div class="w-8 h-8 rounded-lg bg-italia-blue flex items-center justify-center">
            <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/>
            </svg>
          </div>
          <div>
            <h3 class="text-sm font-bold">Registro Attività Recenti</h3>
            <p class="text-[11px] text-slate-300">Aggiornamenti in tempo reale dai Dipartimenti</p>
          </div>
        </div>
        <button 
          @click="$emit('close')"
          class="text-slate-300 hover:text-white p-1 rounded-lg hover:bg-white/10"
        >
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
          </svg>
        </button>
      </div>

      <!-- Feed List -->
      <div class="p-6 overflow-y-auto flex-1 space-y-4 divide-y divide-slate-100">
        <div v-if="activities.length === 0" class="text-center py-12 text-slate-400 text-sm">
          Nessuna attività registrata di recente.
        </div>

        <div 
          v-for="act in activities" 
          :key="act.id" 
          class="pt-3 first:pt-0"
        >
          <div class="flex items-center justify-between text-[11px] text-slate-400 mb-1">
            <span class="font-bold text-italia-blue">{{ act.department_name || branding.org_name }}</span>
            <span>{{ formatTime(act.created_at) }}</span>
          </div>
          <p class="text-xs font-semibold text-slate-800 leading-snug">
            {{ act.description }}
          </p>
          <div class="text-[11px] text-slate-500 mt-1 flex items-center space-x-1">
            <span>Aggiornato da:</span>
            <span class="font-medium text-slate-700">{{ act.user_name }}</span>
          </div>
        </div>
      </div>

      <!-- Drawer Footer -->
      <div class="p-4 bg-slate-50 border-t border-slate-200 text-center">
        <button
          @click="$emit('close')"
          class="w-full py-2 bg-white border border-slate-300 rounded-lg text-xs font-semibold text-slate-700 hover:bg-slate-100 transition-colors shadow-sm"
        >
          Chiudi Registro
        </button>
      </div>

    </div>
  </div>
</template>

<script setup>
import { useBranding } from '../stores/branding'

const { branding } = useBranding()

defineProps({
  isOpen: Boolean,
  activities: {
    type: Array,
    default: () => []
  }
})

defineEmits(['close'])

function formatTime(isoString) {
  if (!isoString) return ''
  const d = new Date(isoString)
  return d.toLocaleDateString('it-IT', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' })
}
</script>
