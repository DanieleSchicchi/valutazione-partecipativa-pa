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
            <span class="text-italia-blue">Coordinamento Valutazione Partecipativa</span>
          </div>
          <h2 class="text-2xl font-black text-italia-dark tracking-tight">
            Gestione e Anagrafica dei Referenti
          </h2>
          <p class="text-sm text-slate-600 mt-1">
            Elenco completo, contatti diretti, stato degli account e invio email mirate ai referenti designati per ciascuna struttura.
          </p>
        </div>

        <div class="flex flex-wrap items-center gap-2.5">
          <button
            @click="exportReferentsCsv"
            class="px-3.5 py-2.5 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-800 border border-slate-300 text-xs font-bold transition-all flex items-center space-x-1.5 cursor-pointer"
            title="Esporta l'elenco dei referenti visualizzati in formato CSV"
          >
            <span>📥 Esporta CSV</span>
          </button>

          <button
            @click="openCreateModal()"
            class="px-4 py-2.5 rounded-lg bg-italia-blue hover:bg-italia-dark text-white text-xs font-bold shadow-md hover:shadow-lg transition-all flex items-center space-x-2 cursor-pointer"
          >
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
            </svg>
            <span>+ Registra Nuovo Referente</span>
          </button>
        </div>
      </div>

      <!-- Quick KPI Counters -->
      <div class="grid grid-cols-2 lg:grid-cols-4 gap-4 mt-6 pt-6 border-t border-slate-100">
        <div class="bg-slate-50 p-3.5 rounded-xl border border-slate-200">
          <div class="text-[10px] font-bold text-slate-500 uppercase tracking-wider">Referenti Censiti</div>
          <div class="text-2xl font-black text-slate-800 mt-0.5">{{ referentsOnlyCount }}</div>
          <div class="text-[11px] text-slate-500 mt-0.5">Su {{ users.length }} utenze totali</div>
        </div>

        <div class="bg-emerald-50/70 p-3.5 rounded-xl border border-emerald-200">
          <div class="text-[10px] font-bold text-emerald-700 uppercase tracking-wider">Account Attivi</div>
          <div class="text-2xl font-black text-emerald-700 mt-0.5">{{ activeReferentsCount }}</div>
          <div class="text-[11px] text-emerald-700/80 mt-0.5">Abilitati all'accesso operativo</div>
        </div>

        <div class="bg-slate-50 p-3.5 rounded-xl border border-slate-200">
          <div class="text-[10px] font-bold text-slate-500 uppercase tracking-wider">Account Disattivati</div>
          <div class="text-2xl font-black text-slate-600 mt-0.5">{{ inactiveReferentsCount }}</div>
          <div class="text-[11px] text-slate-500 mt-0.5">Sospesi o non più in carica</div>
        </div>

        <button
          type="button"
          @click="showMissingDeptsPanel = !showMissingDeptsPanel"
          class="text-left p-3.5 rounded-xl border transition-all cursor-pointer"
          :class="departmentsWithoutReferents.length > 0 ? 'bg-amber-50/80 border-amber-300 hover:bg-amber-100/70' : 'bg-slate-50 border-slate-200'"
        >
          <div class="text-[10px] font-bold uppercase tracking-wider" :class="departmentsWithoutReferents.length > 0 ? 'text-amber-800' : 'text-slate-500'">
            Strutture Senza Referenti
          </div>
          <div class="text-2xl font-black mt-0.5" :class="departmentsWithoutReferents.length > 0 ? 'text-amber-900' : 'text-emerald-700'">
            {{ departmentsWithoutReferents.length }}
          </div>
          <div class="text-[11px] mt-0.5" :class="departmentsWithoutReferents.length > 0 ? 'text-amber-800 font-semibold' : 'text-slate-500'">
            {{ departmentsWithoutReferents.length > 0 ? 'Clicca per visualizzare e assegnare ▾' : 'Tutte le strutture coperte ✓' }}
          </div>
        </button>
      </div>

      <!-- Expandable panel: Departments without active referents -->
      <div
        v-if="showMissingDeptsPanel && departmentsWithoutReferents.length > 0"
        class="mt-4 p-4 rounded-xl bg-amber-50 border border-amber-200 space-y-2.5"
      >
        <div class="flex items-center justify-between">
          <div class="text-xs font-bold text-amber-900">
            ⚠️ Strutture prive di un referente attivo ({{ departmentsWithoutReferents.length }}):
          </div>
          <button @click="showMissingDeptsPanel = false" class="text-xs text-amber-700 hover:text-amber-900 font-bold cursor-pointer">
            Chiudi ✕
          </button>
        </div>
        <div class="flex flex-wrap gap-2">
          <button
            v-for="d in departmentsWithoutReferents"
            :key="d.id"
            @click="openCreateModal(d.id)"
            class="px-2.5 py-1.5 rounded-lg bg-white hover:bg-amber-100 border border-amber-300 text-xs text-slate-800 font-semibold flex items-center gap-1.5 shadow-2xs cursor-pointer"
            title="Clicca per registrare un nuovo referente per questa struttura"
          >
            <span class="font-mono text-[10px] text-amber-800 font-bold">[{{ d.code }}]</span>
            <span class="truncate max-w-[240px]">{{ d.name }}</span>
            <span class="text-italia-blue font-bold">+ Aggiungi</span>
          </button>
        </div>
      </div>
    </div>

    <!-- Filter & Search Toolbar -->
    <div class="bg-white p-4 rounded-xl shadow-sm border border-slate-200 flex flex-col lg:flex-row lg:items-center justify-between gap-3">
      <div class="flex flex-wrap items-center gap-2.5 flex-1">
        <!-- Search input -->
        <div class="relative w-full sm:w-72">
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Cerca referente, email, telefono, ruolo..."
            class="w-full text-xs pl-9 pr-4 py-2 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue focus:border-italia-blue transition-colors"
          />
          <svg class="w-4 h-4 text-slate-400 absolute left-3 top-2.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
          </svg>
        </div>

        <!-- Department filter -->
        <div class="w-full sm:w-64">
          <select
            v-model="selectedDeptFilter"
            class="w-full text-xs px-3 py-2 rounded-lg border border-slate-300 bg-white focus:outline-none focus:ring-2 focus:ring-italia-blue focus:border-italia-blue"
          >
            <option :value="null">Tutte le Strutture ({{ departments.length }})</option>
            <option v-for="d in departments" :key="d.id" :value="d.id">
              {{ d.name }} [{{ d.code }}]
            </option>
          </select>
        </div>

        <!-- Status filter -->
        <div class="w-full sm:w-40">
          <select
            v-model="statusFilter"
            class="w-full text-xs px-3 py-2 rounded-lg border border-slate-300 bg-white focus:outline-none focus:ring-2 focus:ring-italia-blue"
          >
            <option value="">Tutti gli stati</option>
            <option value="ACTIVE">Solo Attivi</option>
            <option value="INACTIVE">Disattivati</option>
          </select>
        </div>

        <!-- Role filter -->
        <div class="w-full sm:w-44">
          <select
            v-model="roleFilter"
            class="w-full text-xs px-3 py-2 rounded-lg border border-slate-300 bg-white focus:outline-none focus:ring-2 focus:ring-italia-blue"
          >
            <option value="">Tutti i ruoli</option>
            <option value="REFERENTE">Solo Referenti</option>
            <option value="COORDINATORE">Solo Coordinamento</option>
          </select>
        </div>

        <!-- Active Filter Badge -->
        <button
          v-if="selectedDeptFilter || statusFilter || roleFilter || searchQuery"
          @click="resetAllFilters"
          class="px-2.5 py-1.5 rounded-lg bg-blue-50 border border-blue-200 text-italia-dark text-xs font-bold hover:bg-blue-100 cursor-pointer"
        >
          ✕ Azzera filtri
        </button>
      </div>

      <div class="flex items-center gap-2 text-xs text-slate-500 shrink-0">
        <span>Visualizzati: <strong>{{ filteredUsers.length }}</strong></span>
        <button
          @click="loadData"
          title="Aggiorna elenco"
          class="p-2 text-slate-500 hover:text-italia-blue hover:bg-slate-100 rounded-lg transition-colors cursor-pointer"
        >
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/>
          </svg>
        </button>
      </div>
    </div>

    <!-- Alert Messages -->
    <div v-if="successMsg" class="p-4 bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-semibold rounded-xl flex items-center justify-between">
      <div class="flex items-center space-x-2">
        <svg class="w-5 h-5 text-emerald-600 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/>
        </svg>
        <span>{{ successMsg }}</span>
      </div>
      <button @click="successMsg = ''" class="text-emerald-500 hover:text-emerald-700 font-bold">✕</button>
    </div>

    <div v-if="errorMsg" class="p-4 bg-red-50 border border-red-200 text-red-800 text-xs font-semibold rounded-xl flex items-center justify-between">
      <div class="flex items-center space-x-2">
        <svg class="w-5 h-5 text-red-600 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
        </svg>
        <span>{{ errorMsg }}</span>
      </div>
      <button @click="errorMsg = ''" class="text-red-500 hover:text-red-700 font-bold">✕</button>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="text-center py-12 bg-white rounded-2xl border border-slate-200">
      <div class="inline-block animate-spin rounded-full h-8 w-8 border-4 border-italia-blue border-t-transparent mb-3"></div>
      <p class="text-xs text-slate-500">Caricamento anagrafica referenti in corso...</p>
    </div>

    <!-- Referents Registry Table -->
    <div v-else class="bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden">
      <div class="overflow-x-auto">
        <table class="w-full text-left border-collapse">
          <thead>
            <tr class="bg-slate-50 text-[11px] font-bold text-slate-600 uppercase tracking-wider border-b border-slate-200">
              <th class="py-3 px-4">Referente</th>
              <th class="py-3 px-4">Struttura</th>
              <th class="py-3 px-4">Qualifica / Ufficio</th>
              <th class="py-3 px-4">Recapiti Istituzionali</th>
              <th class="py-3 px-4 text-center">Stato / Ruolo</th>
              <th class="py-3 px-4 text-right">Azioni</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100 text-xs text-slate-700">
            <tr 
              v-for="u in filteredUsers" 
              :key="u.id" 
              class="hover:bg-slate-50/70 transition-colors"
              :class="!u.is_active ? 'opacity-65 bg-slate-50/40' : ''"
            >
              <!-- Nome Referente & Avatar -->
              <td class="py-3.5 px-4">
                <div class="flex items-center space-x-3">
                  <div 
                    class="w-9 h-9 rounded-full flex items-center justify-center font-bold text-xs shrink-0 shadow-sm"
                    :class="u.role === 'COORDINATORE' ? 'bg-italia-blue text-white' : (u.is_active ? 'bg-slate-100 text-slate-700 border border-slate-300' : 'bg-red-50 text-red-600 border border-red-200')"
                  >
                    {{ getInitials(u.full_name) }}
                  </div>
                  <div>
                    <div class="font-bold text-slate-900 flex items-center gap-1.5">
                      <span>{{ u.full_name }}</span>
                    </div>
                    <div class="text-[11px] text-slate-400">ID: #{{ u.id }}</div>
                  </div>
                </div>
              </td>

              <!-- Struttura -->
              <td class="py-3.5 px-4">
                <div v-if="u.department_name">
                  <div class="font-semibold text-slate-800 line-clamp-2 max-w-[260px]">
                    {{ u.department_name }}
                  </div>
                  <span class="inline-block mt-0.5 px-2 py-0.5 rounded text-[10px] font-bold bg-slate-100 text-slate-600 border border-slate-200">
                    Cod. {{ u.department_code }}
                  </span>
                </div>
                <div v-else class="text-slate-400 italic">
                  Nessuna struttura associata
                </div>
              </td>

              <!-- Qualifica / Incarico -->
              <td class="py-3.5 px-4">
                <div class="text-slate-800 font-medium max-w-[220px]">
                  {{ u.job_title || 'Non specificata' }}
                </div>
              </td>

              <!-- Recapiti: Email & Telefono -->
              <td class="py-3.5 px-4 space-y-1">
                <div class="flex items-center space-x-1.5">
                  <a 
                    :href="`mailto:${u.email}`" 
                    class="text-italia-blue hover:underline font-mono text-[11px]"
                    title="Invia email diretta tramite client predefinito"
                  >
                    {{ u.email }}
                  </a>
                  <button
                    @click="copyEmail(u.email)"
                    title="Copia indirizzo email"
                    class="text-[10px] text-slate-400 hover:text-italia-blue px-1 rounded cursor-pointer"
                  >
                    📋
                  </button>
                </div>
                <div v-if="u.phone" class="flex items-center space-x-1.5">
                  <a 
                    :href="`tel:${u.phone}`" 
                    class="text-slate-700 hover:text-italia-blue font-semibold text-[11px]"
                  >
                    📞 {{ u.phone }}
                  </a>
                </div>
                <div v-else class="text-[11px] text-slate-400 italic">
                  Tel: non inserito
                </div>
              </td>

              <!-- Ruolo & Stato Badge -->
              <td class="py-3.5 px-4 text-center space-y-1">
                <div>
                  <span 
                    class="px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase tracking-wider inline-block"
                    :class="u.role === 'COORDINATORE' ? 'bg-italia-light text-italia-dark border border-italia-blue/30' : 'bg-slate-100 text-slate-700 border border-slate-200'"
                  >
                    {{ u.role }}
                  </span>
                </div>
                <div>
                  <span 
                    class="px-2 py-0.5 rounded-full text-[9px] font-bold uppercase inline-block"
                    :class="u.is_active ? 'bg-emerald-100 text-emerald-800' : 'bg-red-100 text-red-700'"
                  >
                    {{ u.is_active ? '● Attivo' : '○ Disattivato' }}
                  </span>
                </div>
              </td>

              <!-- Azioni -->
              <td class="py-3.5 px-4 text-right whitespace-nowrap space-x-1">
                <button
                  v-if="u.role !== 'COORDINATORE'"
                  @click="openDirectEmailModal(u)"
                  title="Invia email diretta al singolo referente"
                  class="px-2 py-1 text-italia-blue bg-blue-50 hover:bg-blue-100 border border-blue-200 rounded-md transition-colors inline-flex items-center space-x-1 font-bold text-[11px] cursor-pointer"
                >
                  <span>✉️</span>
                  <span class="hidden xl:inline">Email</span>
                </button>

                <button
                  v-if="u.role !== 'COORDINATORE'"
                  @click="toggleUserActive(u)"
                  :title="u.is_active ? 'Disattiva account referente' : 'Riattiva account referente'"
                  class="p-1.5 rounded-md transition-colors cursor-pointer inline-flex items-center"
                  :class="u.is_active ? 'text-amber-600 hover:bg-amber-50' : 'text-emerald-600 hover:bg-emerald-50'"
                >
                  <span class="text-xs">{{ u.is_active ? '⏸️' : '▶️' }}</span>
                </button>

                <button
                  @click="openEditModal(u)"
                  title="Modifica anagrafica e recapiti"
                  class="p-1.5 text-slate-500 hover:text-italia-blue hover:bg-slate-100 rounded-md transition-colors cursor-pointer inline-flex items-center"
                >
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"/>
                  </svg>
                </button>

                <button
                  v-if="u.role !== 'COORDINATORE'"
                  @click="confirmDelete(u)"
                  title="Rimuovi referente"
                  class="p-1.5 text-slate-400 hover:text-red-600 hover:bg-red-50 rounded-md transition-colors cursor-pointer inline-flex items-center"
                >
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/>
                  </svg>
                </button>
              </td>
            </tr>

            <tr v-if="filteredUsers.length === 0">
              <td colspan="6" class="text-center py-10 text-slate-400 text-xs">
                Nessun referente trovato con i criteri di ricerca selezionati.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Direct Single-Referent Email Modal -->
    <div
      v-if="emailModal.show"
      class="fixed inset-0 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center z-50 p-4"
    >
      <div class="bg-white rounded-2xl shadow-2xl border border-slate-200 max-w-2xl w-full overflow-hidden max-h-[92vh] flex flex-col">
        <div class="p-5 bg-gradient-to-r from-italia-blue to-italia-dark text-white flex items-center justify-between shrink-0">
          <div>
            <div class="text-[10px] font-bold uppercase tracking-wider text-blue-200">
              Invio Email Diretto al Singolo Referente
            </div>
            <h3 class="text-base font-black">
              ✉️ Scrivi a {{ emailModal.user?.full_name }}
            </h3>
            <p class="text-[11px] text-blue-100 mt-0.5">
              {{ emailModal.user?.email }} • {{ emailModal.user?.department_name || 'Struttura Organizzativa' }}
            </p>
          </div>
          <button @click="emailModal.show = false" class="text-white/80 hover:text-white p-1 cursor-pointer">✕</button>
        </div>

        <div class="p-6 space-y-4 overflow-y-auto flex-1 text-xs">
          <!-- Template selector -->
          <div class="bg-blue-50/70 p-3.5 rounded-xl border border-blue-200 space-y-2">
            <div class="flex items-center justify-between">
              <label class="font-bold text-italia-dark uppercase tracking-wider text-[11px]">
                Precompila da Modello (opzionale):
              </label>
              <router-link
                :to="`/comunicazioni?user_id=${emailModal.user?.id}`"
                class="text-[11px] font-bold text-italia-blue hover:underline"
              >
                Apri in Modelli &amp; Comunicazioni →
              </router-link>
            </div>
            <select
              v-model="emailModal.selectedTemplateId"
              @change="applyTemplateToDirectEmail"
              class="w-full text-xs px-3 py-2 rounded-lg border border-blue-200 bg-white focus:outline-none focus:ring-2 focus:ring-italia-blue"
            >
              <option :value="null">— Messaggio libero personalizzato —</option>
              <option v-for="t in templates" :key="t.id" :value="t.id">
                {{ t.title }}
              </option>
            </select>
            <div v-if="emailModal.loadingPreview" class="text-[11px] text-italia-blue font-semibold">
              ⏳ Compilazione segnaposto con i dati del referente e della struttura...
            </div>
          </div>

          <div>
            <label class="block font-bold text-slate-700 uppercase tracking-wider mb-1">Destinatario</label>
            <input
              :value="`${emailModal.user?.full_name} <${emailModal.user?.email}>`"
              disabled
              class="w-full text-xs px-3 py-2 rounded-lg border border-slate-200 bg-slate-100 text-slate-700 font-mono"
            />
          </div>

          <div>
            <label class="block font-bold text-slate-700 uppercase tracking-wider mb-1">Oggetto Email *</label>
            <input
              v-model="emailModal.subject"
              type="text"
              placeholder="Oggetto della comunicazione..."
              class="w-full text-xs px-3 py-2 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue"
            />
          </div>

          <div>
            <label class="block font-bold text-slate-700 uppercase tracking-wider mb-1">Testo del Messaggio *</label>
            <textarea
              v-model="emailModal.body"
              rows="9"
              class="w-full text-xs p-3 rounded-xl border border-slate-300 font-sans focus:outline-none focus:ring-2 focus:ring-italia-blue leading-relaxed"
            ></textarea>
          </div>
        </div>

        <div class="p-4 bg-slate-50 border-t border-slate-200 flex flex-wrap items-center justify-between gap-2 shrink-0">
          <button
            type="button"
            @click="copyDirectEmailText"
            class="px-3.5 py-2 rounded-lg bg-white hover:bg-slate-100 text-slate-700 border border-slate-300 text-xs font-bold cursor-pointer"
          >
            📋 Copia Testo
          </button>

          <div class="flex items-center gap-2">
            <button
              type="button"
              @click="emailModal.show = false"
              class="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-200 rounded-lg cursor-pointer"
            >
              Chiudi
            </button>
            <a
              :href="directMailtoHref"
              class="px-5 py-2 rounded-lg bg-italia-blue hover:bg-italia-dark text-white text-xs font-bold shadow-md flex items-center space-x-1.5"
            >
              <span>✉️ Apri nel Client Email</span>
            </a>
          </div>
        </div>
      </div>
    </div>

    <!-- Create / Edit Modal -->
    <div 
      v-if="showModal" 
      class="fixed inset-0 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center z-50 p-4"
    >
      <div class="bg-white rounded-2xl shadow-2xl border border-slate-200 max-w-lg w-full overflow-hidden max-h-[92vh] flex flex-col">
        <div class="p-5 bg-slate-50 border-b border-slate-200 flex items-center justify-between shrink-0">
          <div>
            <div class="text-[10px] font-bold uppercase tracking-wider text-slate-500">
              {{ isEditing ? 'Modifica Anagrafica' : 'Nuova Registrazione' }}
            </div>
            <h3 class="text-lg font-bold text-italia-dark">
              {{ isEditing ? `Modifica Referente: ${formData.full_name}` : 'Aggiungi Referente Dipartimentale' }}
            </h3>
          </div>
          <button @click="showModal = false" class="text-slate-400 hover:text-slate-600 p-1 cursor-pointer">✕</button>
        </div>

        <form @submit.prevent="saveUser" class="p-6 space-y-4 overflow-y-auto flex-1">
          <!-- Nome e Cognome -->
          <div>
            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
              Nome e Cognome *
            </label>
            <input
              v-model="formData.full_name"
              type="text"
              required
              placeholder="es. Dott. Mario Rossi"
              class="w-full text-xs px-3 py-2 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue focus:border-italia-blue"
            />
          </div>

          <!-- Email istituzionale -->
          <div>
            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
              Email Istituzionale *
            </label>
            <input
              v-model="formData.email"
              type="email"
              required
              placeholder="es. mario.rossi@ente.example.it"
              class="w-full text-xs px-3 py-2 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue focus:border-italia-blue"
            />
          </div>

          <!-- Password (Optional when editing) -->
          <div>
            <div class="flex items-center justify-between mb-1">
              <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider">
                Password {{ isEditing ? '(lascia vuoto per non modificare)' : '*' }}
              </label>
              <button
                type="button"
                @click="generateRandomPassword"
                class="text-[11px] font-bold text-italia-blue hover:underline cursor-pointer"
              >
                🎲 Genera password
              </button>
            </div>
            <div class="relative">
              <input
                v-model="formData.password"
                :type="showPassword ? 'text' : 'password'"
                :required="!isEditing"
                placeholder="••••••••"
                class="w-full text-xs pl-3 pr-16 py-2 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue focus:border-italia-blue font-mono"
              />
              <button
                type="button"
                @click="showPassword = !showPassword"
                class="absolute right-2.5 top-1.5 text-[11px] font-bold text-slate-500 hover:text-slate-800 cursor-pointer"
              >
                {{ showPassword ? 'Nascondi' : 'Mostra' }}
              </button>
            </div>
          </div>

          <!-- Struttura / Dipartimento -->
          <div>
            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
              Struttura / Dipartimento *
            </label>
            <select
              v-model="formData.department_id"
              required
              class="w-full text-xs px-3 py-2 rounded-lg border border-slate-300 bg-white focus:outline-none focus:ring-2 focus:ring-italia-blue focus:border-italia-blue"
            >
              <option :value="null" disabled>Seleziona la struttura di appartenenza...</option>
              <option v-for="d in departments" :key="d.id" :value="d.id">
                {{ d.name }} [{{ d.code }}]
              </option>
            </select>
          </div>

          <!-- Qualifica / Incarico / Ufficio -->
          <div>
            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
              Qualifica / Incarico / Ufficio di Servizio
            </label>
            <input
              v-model="formData.job_title"
              type="text"
              placeholder="es. Funzionario Direttivo - Servizio URP e Monitoraggio"
              class="w-full text-xs px-3 py-2 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue focus:border-italia-blue"
            />
          </div>

          <!-- Recapito telefonico -->
          <div>
            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
              Telefono Istituzionale / Interno
            </label>
            <input
              v-model="formData.phone"
              type="text"
              placeholder="es. 000 1234567"
              class="w-full text-xs px-3 py-2 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue focus:border-italia-blue"
            />
          </div>

          <!-- Stato attivo -->
          <div class="flex items-center space-x-2 pt-2">
            <input
              id="is_active_checkbox"
              v-model="formData.is_active"
              type="checkbox"
              class="rounded text-italia-blue focus:ring-italia-blue"
            />
            <label for="is_active_checkbox" class="text-xs font-semibold text-slate-700">
              Account attivo e abilitato all'accesso
            </label>
          </div>

          <!-- Buttons -->
          <div class="flex items-center justify-end space-x-3 pt-4 border-t border-slate-100">
            <button
              type="button"
              @click="showModal = false"
              class="px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-lg transition-colors cursor-pointer"
            >
              Annulla
            </button>
            <button
              type="submit"
              :disabled="saving"
              class="px-5 py-2 text-xs font-bold text-white bg-italia-blue hover:bg-italia-dark rounded-lg shadow transition-colors disabled:opacity-50 cursor-pointer"
            >
              <span v-if="saving">Salvataggio...</span>
              <span v-else>{{ isEditing ? 'Aggiorna Referente' : 'Salva Referente' }}</span>
            </button>
          </div>
        </form>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '../services/api'
import { useBranding } from '../stores/branding'

const route = useRoute()
const router = useRouter()
const { branding } = useBranding()

const users = ref([])
const departments = ref([])
const templates = ref([])
const loading = ref(false)
const saving = ref(false)
const successMsg = ref('')
const errorMsg = ref('')

const searchQuery = ref('')
const selectedDeptFilter = ref(null)
const statusFilter = ref('')
const roleFilter = ref('')
const showMissingDeptsPanel = ref(false)

const showModal = ref(false)
const isEditing = ref(false)
const editingUserId = ref(null)
const showPassword = ref(false)

const formData = ref({
  full_name: '',
  email: '',
  password: '',
  department_id: null,
  job_title: '',
  phone: '',
  role: 'REFERENTE',
  is_active: true
})

const emailModal = ref({
  show: false,
  user: null,
  selectedTemplateId: null,
  subject: '',
  body: '',
  loadingPreview: false
})

const referentsOnlyCount = computed(() => users.value.filter(u => u.role === 'REFERENTE').length)
const activeReferentsCount = computed(() => users.value.filter(u => u.role === 'REFERENTE' && u.is_active).length)
const inactiveReferentsCount = computed(() => users.value.filter(u => u.role === 'REFERENTE' && !u.is_active).length)

const departmentsWithoutReferents = computed(() => {
  const activeDeptIds = new Set(
    users.value
      .filter(u => u.role === 'REFERENTE' && u.is_active && u.department_id)
      .map(u => u.department_id)
  )
  return departments.value.filter(d => !activeDeptIds.has(d.id))
})

function getInitials(name) {
  if (!name) return branding.org_acronym || 'PA'
  const parts = name.replace(/Dott\.|Dott\.ssa|Ing\.|Arch\.|Geom\./gi, '').trim().split(' ')
  if (parts.length >= 2) return `${parts[0][0]}${parts[1][0]}`.toUpperCase()
  return name.slice(0, 2).toUpperCase()
}

const filteredUsers = computed(() => {
  return users.value.filter(u => {
    if (selectedDeptFilter.value && u.department_id !== selectedDeptFilter.value) {
      return false
    }
    if (statusFilter.value === 'ACTIVE' && !u.is_active) {
      return false
    }
    if (statusFilter.value === 'INACTIVE' && u.is_active) {
      return false
    }
    if (roleFilter.value && u.role !== roleFilter.value) {
      return false
    }
    if (searchQuery.value.trim()) {
      const q = searchQuery.value.toLowerCase()
      const matchName = u.full_name?.toLowerCase().includes(q)
      const matchEmail = u.email?.toLowerCase().includes(q)
      const matchDept = u.department_name?.toLowerCase().includes(q) || u.department_code?.toLowerCase().includes(q)
      const matchPhone = u.phone?.toLowerCase().includes(q)
      const matchJob = u.job_title?.toLowerCase().includes(q)
      return matchName || matchEmail || matchDept || matchPhone || matchJob
    }
    return true
  })
})

const directMailtoHref = computed(() => {
  if (!emailModal.value.user?.email) return '#'
  const to = emailModal.value.user.email
  const subject = encodeURIComponent(emailModal.value.subject || '')
  const body = encodeURIComponent(emailModal.value.body || '')
  return `mailto:${to}?subject=${subject}&body=${body}`
})

async function loadData() {
  loading.value = true
  errorMsg.value = ''
  try {
    const [usersData, deptsData, tmplsData] = await Promise.all([
      api.getUsers(),
      api.getDepartments(),
      api.getCommunicationTemplates().catch(() => [])
    ])
    users.value = usersData
    departments.value = deptsData
    templates.value = tmplsData
  } catch (err) {
    errorMsg.value = `Errore durante il caricamento dei referenti: ${err.message}`
  } finally {
    loading.value = false
  }
}

function resetAllFilters() {
  searchQuery.value = ''
  selectedDeptFilter.value = null
  statusFilter.value = ''
  roleFilter.value = ''
  router.replace({ query: {} })
}

function openCreateModal(presetDeptId = null) {
  isEditing.value = false
  editingUserId.value = null
  showPassword.value = false
  const defaultDeptId = presetDeptId || selectedDeptFilter.value || (departments.value.length > 0 ? departments.value[0].id : null)
  formData.value = {
    full_name: '',
    email: '',
    password: '',
    department_id: defaultDeptId,
    job_title: '',
    phone: '',
    role: 'REFERENTE',
    is_active: true
  }
  showModal.value = true
}

function openEditModal(user) {
  isEditing.value = true
  editingUserId.value = user.id
  showPassword.value = false
  formData.value = {
    full_name: user.full_name,
    email: user.email,
    password: '',
    department_id: user.department_id,
    job_title: user.job_title || '',
    phone: user.phone || '',
    role: user.role,
    is_active: user.is_active
  }
  showModal.value = true
}

function generateRandomPassword() {
  const chars = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghjkmnpqrstuvwxyz23456789'
  const bytes = new Uint8Array(10)
  if (typeof window !== 'undefined' && window.crypto?.getRandomValues) {
    window.crypto.getRandomValues(bytes)
  } else {
    for (let i = 0; i < bytes.length; i++) bytes[i] = Math.floor(Math.random() * 256)
  }
  let pwd = ''
  for (let i = 0; i < bytes.length; i++) {
    pwd += chars.charAt(bytes[i] % chars.length)
  }
  pwd += '!9'
  formData.value.password = pwd
  showPassword.value = true
}

async function saveUser() {
  saving.value = true
  errorMsg.value = ''
  successMsg.value = ''
  try {
    if (isEditing.value) {
      const payload = {
        full_name: formData.value.full_name,
        email: formData.value.email,
        department_id: formData.value.department_id,
        job_title: formData.value.job_title,
        phone: formData.value.phone,
        is_active: formData.value.is_active
      }
      if (formData.value.password) {
        payload.password = formData.value.password
      }
      await api.updateUser(editingUserId.value, payload)
      successMsg.value = `Referente ${formData.value.full_name} aggiornato con successo.`
    } else {
      await api.createUser(formData.value)
      successMsg.value = `Referente ${formData.value.full_name} registrato con successo.`
    }
    showModal.value = false
    await loadData()
  } catch (err) {
    errorMsg.value = `Impossibile salvare i dati del referente: ${err.message}`
  } finally {
    saving.value = false
  }
}

async function toggleUserActive(user) {
  const nextState = !user.is_active
  const actionLabel = nextState ? 'riattivare' : 'disattivare'
  if (!confirm(`Vuoi ${actionLabel} l'account di ${user.full_name}?`)) return
  errorMsg.value = ''
  successMsg.value = ''
  try {
    await api.updateUser(user.id, { is_active: nextState })
    successMsg.value = `Account di ${user.full_name} ${nextState ? 'riattivato' : 'disattivato'} con successo.`
    await loadData()
  } catch (err) {
    errorMsg.value = `Errore durante l'aggiornamento stato: ${err.message}`
  }
}

async function confirmDelete(user) {
  if (!confirm(`Sei sicuro di voler rimuovere definitivamente il referente ${user.full_name} (${user.email})?`)) {
    return
  }
  errorMsg.value = ''
  successMsg.value = ''
  try {
    await api.deleteUser(user.id)
    successMsg.value = `Referente ${user.full_name} rimosso con successo.`
    await loadData()
  } catch (err) {
    errorMsg.value = `Errore durante l'eliminazione: ${err.message}`
  }
}

function openDirectEmailModal(user) {
  emailModal.value = {
    show: true,
    user,
    selectedTemplateId: null,
    subject: `[Valutazione Partecipativa] Comunicazione per ${user.department_name || 'la Struttura'}`,
    body: (
      `Gentile ${user.full_name},\n` +
      `in qualità di Referente per la Valutazione Partecipativa (${user.department_name || 'Struttura Organizzativa'}),\n\n` +
      `con la presente...\n\n` +
      `Cordiali saluti,\n` +
      `Struttura di Coordinamento Valutazione Partecipativa\n` +
      `${branding.org_name}${branding.org_subtitle ? ' - ' + branding.org_subtitle : ''}`
    ),
    loadingPreview: false
  }
}

async function applyTemplateToDirectEmail() {
  if (!emailModal.value.selectedTemplateId || !emailModal.value.user) {
    openDirectEmailModal(emailModal.value.user)
    return
  }
  emailModal.value.loadingPreview = true
  try {
    const preview = await api.previewCommunication({
      template_id: emailModal.value.selectedTemplateId,
      user_id: emailModal.value.user.id
    })
    emailModal.value.subject = preview.subject
    emailModal.value.body = preview.body
  } catch (err) {
    alert(`Impossibile precompilare il modello: ${err.message}`)
  } finally {
    emailModal.value.loadingPreview = false
  }
}

async function copyDirectEmailText() {
  try {
    await navigator.clipboard.writeText(`Oggetto: ${emailModal.value.subject}\n\n${emailModal.value.body}`)
    successMsg.value = 'Testo della email copiato negli appunti.'
  } catch (e) {
    alert('Impossibile copiare negli appunti.')
  }
}

async function copyEmail(email) {
  try {
    await navigator.clipboard.writeText(email)
    successMsg.value = `Indirizzo ${email} copiato negli appunti.`
    setTimeout(() => { if (successMsg.value.includes(email)) successMsg.value = '' }, 2500)
  } catch (e) {
    // ignore
  }
}

function exportReferentsCsv() {
  const rows = [
    ['Nome e Cognome', 'Email', 'Telefono', 'Qualifica / Ufficio', 'Struttura', 'Codice', 'Ruolo', 'Stato']
  ]
  for (const u of filteredUsers.value) {
    rows.push([
      u.full_name || '',
      u.email || '',
      u.phone || '',
      u.job_title || '',
      u.department_name || '',
      u.department_code || '',
      u.role || '',
      u.is_active ? 'Attivo' : 'Disattivato'
    ])
  }
  const csvContent = '\ufeff' + rows.map(r => r.map(v => `"${String(v).replace(/"/g, '""')}"`).join(';')).join('\n')
  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `referenti_valutazione_partecipativa_${new Date().toISOString().slice(0, 10)}.csv`
  document.body.appendChild(a)
  a.click()
  URL.revokeObjectURL(url)
  a.remove()
}

onMounted(async () => {
  await loadData()
  if (route.query.department_id) {
    selectedDeptFilter.value = parseInt(route.query.department_id, 10)
  }
})

watch(() => route.query.department_id, (newVal) => {
  if (newVal) {
    selectedDeptFilter.value = parseInt(newVal, 10)
  } else {
    selectedDeptFilter.value = null
  }
})
</script>
