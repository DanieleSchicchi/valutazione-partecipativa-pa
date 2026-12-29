<template>
  <div 
    v-if="isOpen" 
    class="fixed inset-0 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center z-50 p-4"
  >
    <div class="bg-white rounded-2xl shadow-2xl border border-slate-200 max-w-xl w-full overflow-hidden animate-in fade-in zoom-in-95 duration-150">
      
      <!-- Modal Header -->
      <div class="p-5 bg-gradient-to-r from-slate-900 to-italia-dark text-white flex items-center justify-between">
        <div>
          <div class="flex items-center space-x-2 text-[10px] font-black uppercase tracking-wider text-brand-accent">
            <span>Assistenza &amp; Supporto Operativo</span>
            <template v-if="branding.org_subtitle">
              <span>•</span>
              <span>{{ branding.org_subtitle }}</span>
            </template>
          </div>
          <h3 class="text-lg font-bold mt-0.5">
            Modulo Segnalazione Problemi
          </h3>
          <p class="text-xs text-slate-300">
            Invia una segnalazione tecnica o una richiesta di chiarimento alla Struttura di Coordinamento
          </p>
        </div>
        <button 
          @click="closeModal" 
          class="text-slate-300 hover:text-white p-1 rounded-md transition-colors"
        >
          ✕
        </button>
      </div>

      <!-- Success Notification inside modal -->
      <div v-if="successTicketId" class="p-8 text-center space-y-4">
        <div class="w-14 h-14 bg-emerald-100 text-emerald-700 rounded-full flex items-center justify-center text-2xl mx-auto font-black shadow-inner">
          ✓
        </div>
        <div class="space-y-1">
          <h4 class="text-base font-black text-slate-900">Segnalazione Inviata con Successo!</h4>
          <p class="text-xs text-slate-600 max-w-md mx-auto">
            La tua richiesta è stata registrata con il codice <strong>#{{ successTicketId }}</strong> ed è stata inoltrata alla Struttura di Coordinamento.
          </p>
        </div>
        <div v-if="branding.org_email" class="p-3 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-600 inline-block font-mono">
          Email coordinamento: {{ branding.org_email }}
        </div>
        <div class="pt-2">
          <button
            @click="closeModal"
            class="px-6 py-2.5 bg-italia-blue hover:bg-italia-dark text-white rounded-lg text-xs font-bold transition-all shadow-md"
          >
            Chiudi
          </button>
        </div>
      </div>

      <!-- Form Body -->
      <form v-else @submit.prevent="submitTicket" class="p-6 space-y-4 max-h-[80vh] overflow-y-auto">
        <!-- Error Alert -->
        <div v-if="errorMsg" class="p-3 bg-red-50 border border-red-200 text-red-800 text-xs rounded-lg flex items-center space-x-2">
          <svg class="w-4 h-4 text-red-500 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
          </svg>
          <span>{{ errorMsg }}</span>
        </div>

        <!-- Categoria e Priorità -->
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <div>
            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
              Tipologia Segnalazione *
            </label>
            <select
              v-model="form.category"
              required
              class="w-full text-xs px-3 py-2 rounded-lg border border-slate-300 bg-white focus:outline-none focus:ring-2 focus:ring-italia-blue"
            >
              <option value="TECNICO">Problema Tecnico / Piattaforma</option>
              <option value="METODOLOGICO">Chiarimento Metodologico 5 Fasi</option>
              <option value="ACCESSO">Utenze / Anagrafica / Accesso</option>
              <option value="ALTRO">Altro quesito o richiesta</option>
            </select>
          </div>

          <div>
            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
              Livello di Urgenza *
            </label>
            <select
              v-model="form.priority"
              required
              class="w-full text-xs px-3 py-2 rounded-lg border border-slate-300 bg-white focus:outline-none focus:ring-2 focus:ring-italia-blue"
            >
              <option value="BASSA">Bassa (quesito ordinario)</option>
              <option value="NORMALE">Normale</option>
              <option value="URGENTE">Urgente (blocco attività)</option>
            </select>
          </div>
        </div>

        <!-- Fase di Riferimento (opzionale) -->
        <div>
          <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
            Fase di Riferimento (se applicabile)
          </label>
          <select
            v-model="form.phase_number"
            class="w-full text-xs px-3 py-2 rounded-lg border border-slate-300 bg-white focus:outline-none focus:ring-2 focus:ring-italia-blue"
          >
            <option :value="null">Problema Generale / Non legato a una singola fase</option>
            <option :value="1">Fase 1: Scelta della prestazione erogata</option>
            <option :value="2">Fase 2: Mapping degli stakeholders</option>
            <option :value="3">Fase 3: Focus group con gli stakeholders</option>
            <option :value="4">Fase 4: Implementazione miglioramenti</option>
            <option :value="5">Fase 5: Customer satisfaction</option>
          </select>
        </div>

        <!-- Titolo / Oggetto -->
        <div>
          <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
            Oggetto della Segnalazione *
          </label>
          <input
            v-model="form.title"
            type="text"
            required
            placeholder="es. Errore salvataggio dati Fase 3, Richiesta integrazione referenti..."
            class="w-full text-xs px-3 py-2 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue"
          />
        </div>

        <!-- Descrizione dettagliata -->
        <div>
          <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
            Descrizione Dettagliata del Problema *
          </label>
          <textarea
            v-model="form.description"
            required
            rows="4"
            placeholder="Descrivi in modo chiaro il problema riscontrato, la schermata interessata o il chiarimento richiesto..."
            class="w-full text-xs p-3 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue leading-relaxed"
          ></textarea>
        </div>

        <!-- Recapiti per riscontro -->
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-2 border-t border-slate-100">
          <div>
            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
              Email per Riscontro
            </label>
            <input
              v-model="form.contact_email"
              type="email"
              required
              class="w-full text-xs px-3 py-2 rounded-lg border border-slate-300 bg-slate-50 focus:outline-none focus:ring-2 focus:ring-italia-blue"
            />
          </div>

          <div>
            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
              Telefono / Interno d'Ufficio
            </label>
            <input
              v-model="form.contact_phone"
              type="text"
              placeholder="es. 000 1234567"
              class="w-full text-xs px-3 py-2 rounded-lg border border-slate-300 bg-slate-50 focus:outline-none focus:ring-2 focus:ring-italia-blue"
            />
          </div>
        </div>

        <!-- Buttons -->
        <div class="flex items-center justify-end space-x-3 pt-4 border-t border-slate-200">
          <button
            type="button"
            @click="closeModal"
            class="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-lg transition-colors"
          >
            Annulla
          </button>
          <button
            type="submit"
            :disabled="submitting"
            class="px-5 py-2.5 bg-italia-blue hover:bg-italia-dark text-white rounded-lg text-xs font-bold shadow-md hover:shadow-lg transition-all disabled:opacity-50 flex items-center space-x-1.5"
          >
            <span v-if="submitting">Invio in corso...</span>
            <span v-else>Invia Segnalazione</span>
          </button>
        </div>
      </form>

    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { api } from '../services/api'
import { useAuth } from '../stores/auth'
import { useBranding } from '../stores/branding'

const props = defineProps({
  isOpen: {
    type: Boolean,
    default: false
  },
  initialPhase: {
    type: Number,
    default: null
  }
})

const emit = defineEmits(['close', 'created'])
const { user } = useAuth()
const { branding } = useBranding()

const submitting = ref(false)
const errorMsg = ref('')
const successTicketId = ref(null)

const form = ref({
  category: 'TECNICO',
  priority: 'NORMALE',
  phase_number: null,
  title: '',
  description: '',
  contact_email: '',
  contact_phone: '',
  department_id: null
})

watch(() => props.isOpen, (val) => {
  if (val) {
    resetForm()
  }
})

function resetForm() {
  errorMsg.value = ''
  successTicketId.value = null
  form.value = {
    category: 'TECNICO',
    priority: 'NORMALE',
    phase_number: props.initialPhase || null,
    title: '',
    description: '',
    contact_email: user.value?.email || '',
    contact_phone: user.value?.phone || '',
    department_id: user.value?.departmentId || null
  }
}

function closeModal() {
  emit('close')
}

async function submitTicket() {
  errorMsg.value = ''
  submitting.value = true
  try {
    const res = await api.createTicket(form.value)
    successTicketId.value = res.id
    emit('created', res)
  } catch (err) {
    errorMsg.value = `Errore durante l'invio della segnalazione: ${err.message}`
  } finally {
    submitting.value = false
  }
}
</script>
