<template>
  <div v-if="isOpen" class="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4">
    <div class="bg-white rounded-2xl shadow-2xl max-w-2xl w-full max-h-[90vh] flex flex-col overflow-hidden animate-in fade-in zoom-in-95 duration-200">
      
      <!-- Modal Header -->
      <div class="bg-italia-dark px-6 py-4 flex items-center justify-between text-white">
        <div class="flex items-center space-x-3">
          <div class="w-9 h-9 rounded-lg bg-italia-blue flex items-center justify-center">
            <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z"/>
            </svg>
          </div>
          <div>
            <h3 class="text-base font-bold leading-tight">Note e Feedback di Coordinamento</h3>
            <p class="text-xs text-slate-300">
              Dialogo collaborativo tra Struttura di Coordinamento e {{ departmentName }}
            </p>
          </div>
        </div>
        <button 
          @click="$emit('close')"
          class="text-slate-300 hover:text-white p-1 rounded-lg hover:bg-white/10 transition-colors"
        >
          <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
          </svg>
        </button>
      </div>

      <!-- Notes List -->
      <div class="p-6 overflow-y-auto flex-1 space-y-4 bg-slate-50">
        <div v-if="notes.length === 0" class="text-center py-8">
          <div class="w-12 h-12 rounded-full bg-slate-200 text-slate-400 mx-auto flex items-center justify-center mb-2">
            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 8h10M7 12h4m1 8l-4-4H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-3l-4 4z"/>
            </svg>
          </div>
          <p class="text-sm font-semibold text-slate-600">Nessuna nota o osservazione presente.</p>
          <p class="text-xs text-slate-400">Inserisci un messaggio per avviare il confronto o richiedere chiarimenti.</p>
        </div>

        <div 
          v-for="note in notes" 
          :key="note.id"
          class="p-4 rounded-xl border bg-white shadow-sm transition-all"
          :class="note.is_resolved ? 'border-slate-200 opacity-70 bg-slate-50' : 'border-italia-blue/30'"
        >
          <div class="flex items-start justify-between gap-2 mb-2">
            <div class="flex items-center space-x-2">
              <span 
                class="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded-full"
                :class="note.author_role === 'COORDINATORE' ? 'bg-italia-blue text-white' : 'bg-emerald-100 text-emerald-800'"
              >
                {{ note.author_role === 'COORDINATORE' ? 'Coordinamento' : 'Referente' }}
              </span>
              <span class="text-xs font-bold text-slate-800">{{ note.author_name }}</span>
              <span v-if="note.phase_number" class="text-[11px] font-semibold text-italia-dark bg-italia-light px-2 py-0.5 rounded">
                Fase {{ note.phase_number }}
              </span>
            </div>

            <div class="flex items-center space-x-2">
              <span class="text-[11px] text-slate-400">
                {{ formatDate(note.created_at) }}
              </span>
              <button 
                @click="toggleResolve(note)"
                type="button"
                :title="note.is_resolved ? 'Riapri nota' : 'Segna come risolta'"
                class="text-xs px-2 py-0.5 rounded font-medium transition-colors"
                :class="note.is_resolved ? 'bg-emerald-100 text-emerald-800 hover:bg-emerald-200' : 'bg-slate-200 text-slate-700 hover:bg-slate-300'"
              >
                {{ note.is_resolved ? '✓ Risolta' : 'Segna Risolta' }}
              </button>
            </div>
          </div>

          <p class="text-sm text-slate-700 whitespace-pre-wrap leading-relaxed">
            {{ note.content }}
          </p>
        </div>
      </div>

      <!-- Add Note Form -->
      <div class="p-4 bg-white border-t border-slate-200">
        <form @submit.prevent="submitNote" class="space-y-3">
          <div class="flex items-center justify-between">
            <label class="text-xs font-bold text-slate-700 uppercase tracking-wider">
              Aggiungi Nota / Osservazione
            </label>
            <div class="flex items-center space-x-2">
              <label class="text-xs text-slate-500">Riferita alla:</label>
              <select 
                v-model="newNotePhase"
                class="text-xs border border-slate-300 rounded-md px-2 py-1 bg-white text-slate-700 focus:outline-none focus:ring-1 focus:ring-italia-blue"
              >
                <option :value="null">Generale</option>
                <option :value="1">Fase 1 - Scelta Prestazione</option>
                <option :value="2">Fase 2 - Mapping Stakeholder</option>
                <option :value="3">Fase 3 - Focus Group</option>
                <option :value="4">Fase 4 - Miglioramenti Criticità</option>
                <option :value="5">Fase 5 - Customer Satisfaction</option>
              </select>
            </div>
          </div>

          <textarea
            v-model="newNoteContent"
            rows="3"
            required
            placeholder="Scrivi qui il feedback, la richiesta di chiarimento o la risposta..."
            class="w-full text-sm rounded-lg border border-slate-300 p-3 focus:outline-none focus:ring-2 focus:ring-italia-blue focus:border-italia-blue resize-none"
          ></textarea>

          <div class="flex items-center justify-end space-x-2">
            <button
              type="button"
              @click="$emit('close')"
              class="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-lg transition-colors"
            >
              Chiudi
            </button>
            <button
              type="submit"
              :disabled="loading || !newNoteContent.trim()"
              class="px-4 py-2 text-xs font-bold text-white bg-italia-blue hover:bg-italia-dark rounded-lg transition-colors disabled:opacity-50 shadow-sm flex items-center space-x-1.5"
            >
              <span>Invia Nota</span>
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8"/>
              </svg>
            </button>
          </div>
        </form>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { api } from '../services/api'

const props = defineProps({
  isOpen: Boolean,
  evaluationId: Number,
  departmentName: String,
  notes: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['close', 'note-added', 'note-updated'])

const newNoteContent = ref('')
const newNotePhase = ref(null)
const loading = ref(false)

function formatDate(isoString) {
  if (!isoString) return ''
  const d = new Date(isoString)
  return d.toLocaleDateString('it-IT', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' })
}

async function submitNote() {
  if (!newNoteContent.value.trim()) return
  loading.value = true
  try {
    const created = await api.addNote(props.evaluationId, newNoteContent.value.trim(), newNotePhase.value)
    newNoteContent.value = ''
    newNotePhase.value = null
    emit('note-added', created)
  } catch (err) {
    alert(err.message)
  } finally {
    loading.value = false
  }
}

async function toggleResolve(note) {
  try {
    const updated = await api.resolveNote(note.id, !note.is_resolved)
    emit('note-updated', updated)
  } catch (err) {
    alert(err.message)
  }
}
</script>
