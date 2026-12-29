<template>
  <div class="space-y-6">
    <!-- Header & Breadcrumbs -->
    <div class="bg-white p-6 rounded-2xl shadow-sm border border-slate-200">
      <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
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
          <h2 class="text-2xl font-black text-italia-dark tracking-tight flex items-center gap-2">
            <span>Gestione Strutture e Dipartimenti</span>
          </h2>
          <p class="text-sm text-slate-600 mt-1 max-w-3xl">
            Configurazione del perimetro delle strutture partecipanti per ciascuna annualità di Valutazione Partecipativa,
            inserimento manuale di nuovi uffici o dipartimenti, e importazione massiva da tracciato standard CSV.
          </p>
        </div>

        <!-- Year Selector and Navigation Actions -->
        <div class="flex flex-wrap items-center gap-2.5">
          <div class="flex items-center space-x-2 bg-slate-50 px-3 py-2 rounded-xl border border-slate-200">
            <label class="text-xs font-bold text-slate-600 uppercase">Annualità:</label>
            <select
              v-model="selectedCampaignId"
              @change="onCampaignChange"
              class="text-xs font-bold px-2.5 py-1.5 rounded-lg border border-slate-300 bg-white text-slate-800 focus:outline-none focus:ring-2 focus:ring-italia-blue"
            >
              <option v-for="c in campaigns" :key="c.id" :value="c.id">
                Anno {{ c.year }} {{ c.is_active ? '🟢 (In Corso)' : (c.is_suspended ? '⏸️ (Sospesa)' : '🔒 (Chiusa)') }}
              </option>
            </select>
          </div>

          <router-link
            to="/controllo-cicli"
            class="px-3 py-2 rounded-xl border border-slate-200 bg-white hover:bg-slate-50 text-slate-700 text-xs font-bold transition-all flex items-center space-x-1.5 shadow-2xs"
            title="Apri pannello di controllo apertura e chiusura annualità"
          >
            <span>⚙️ Controllo Annualità</span>
          </router-link>
        </div>
      </div>

      <!-- Action Toolbar -->
      <div class="mt-6 pt-5 border-t border-slate-100 flex flex-wrap items-center justify-between gap-3">
        <div class="flex flex-wrap items-center gap-2.5">
          <!-- Copy from previous year button -->
          <button
            @click="openCopyPreviousModal"
            :disabled="!selectedCampaign || loading"
            class="px-3.5 py-2 rounded-xl bg-italia-light text-italia-dark hover:bg-italia-blue hover:text-white border border-italia-blue/20 text-xs font-bold transition-all flex items-center space-x-2 shadow-2xs disabled:opacity-50"
            title="Importa e allinea le strutture partecipanti dall'annualità precedente"
          >
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7v8a2 2 0 002 2h6M8 7V5a2 2 0 012-2h4.586a1 1 0 01.707.293l4.414 4.414a1 1 0 01.293.707V15a2 2 0 01-2 2h-2M8 7H6a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2v-2"/>
            </svg>
            <span>📥 Importa da Anno Precedente</span>
          </button>

          <!-- Upload CSV button -->
          <button
            @click="openCsvModal"
            class="px-3.5 py-2 rounded-xl bg-emerald-50 hover:bg-emerald-100 text-emerald-800 border border-emerald-300 text-xs font-bold transition-all flex items-center space-x-2 shadow-2xs"
            title="Importa strutture da file CSV istituzionale"
          >
            <svg class="w-4 h-4 text-emerald-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12"/>
            </svg>
            <span>📄 Carica da File CSV</span>
          </button>

          <!-- Download template CSV -->
          <button
            @click="downloadTemplate"
            class="px-3 py-2 rounded-xl bg-slate-50 hover:bg-slate-100 text-slate-700 border border-slate-200 text-xs font-semibold transition-all flex items-center space-x-1.5"
            title="Scarica il modello ufficiale CSV per l'inserimento dipartimenti"
          >
            <svg class="w-4 h-4 text-slate-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/>
            </svg>
            <span>⬇️ Modello CSV</span>
          </button>
        </div>

        <div>
          <!-- Manual add structure button -->
          <button
            @click="openCreateModal"
            class="px-4 py-2 rounded-xl bg-italia-blue hover:bg-italia-dark text-white text-xs font-bold shadow-md hover:shadow-lg transition-all flex items-center space-x-2"
          >
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
            </svg>
            <span>+ Aggiungi Struttura a Mano</span>
          </button>
        </div>
      </div>

      <!-- Quick KPI Counters -->
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mt-6 pt-5 border-t border-slate-100">
        <div class="bg-slate-50 p-3.5 rounded-xl border border-slate-200">
          <div class="text-[11px] font-bold text-slate-500 uppercase tracking-wider">Partecipanti Anno {{ selectedYear }}</div>
          <div class="text-2xl font-black text-italia-dark mt-0.5">{{ campaignParticipating.length }}</div>
          <div class="text-[11px] text-slate-500 mt-0.5">Strutture nel perimetro di valutazione</div>
        </div>

        <div class="bg-slate-50 p-3.5 rounded-xl border border-slate-200">
          <div class="text-[11px] font-bold text-slate-500 uppercase tracking-wider">Anagrafica Generale</div>
          <div class="text-2xl font-black text-slate-800 mt-0.5">{{ allDepartments.length }}</div>
          <div class="text-[11px] text-slate-500 mt-0.5">Dipartimenti e Uffici Speciali censiti</div>
        </div>

        <div class="bg-slate-50 p-3.5 rounded-xl border border-slate-200">
          <div class="text-[11px] font-bold text-slate-500 uppercase tracking-wider">Valutazioni Avviate</div>
          <div class="text-2xl font-black text-emerald-600 mt-0.5">{{ evaluationsStartedCount }}</div>
          <div class="text-[11px] text-slate-500 mt-0.5">Schede con fasi o servizio impostati</div>
        </div>

        <div class="bg-slate-50 p-3.5 rounded-xl border border-slate-200">
          <div class="text-[11px] font-bold text-slate-500 uppercase tracking-wider">Non Ancora nel Perimetro</div>
          <div class="text-2xl font-black text-amber-600 mt-0.5">{{ availableDepartments.length }}</div>
          <div class="text-[11px] text-slate-500 mt-0.5">Strutture pronte per essere incluse</div>
        </div>
      </div>
    </div>

    <!-- Alert Messages -->
    <div v-if="successMsg" class="p-4 bg-emerald-50 border border-emerald-300 rounded-xl flex items-center justify-between text-emerald-800 text-xs shadow-xs">
      <div class="flex items-center space-x-2">
        <span>✅</span>
        <span class="font-semibold">{{ successMsg }}</span>
      </div>
      <button @click="successMsg = ''" class="text-emerald-600 hover:text-emerald-900 font-bold">✕</button>
    </div>

    <div v-if="errorMsg" class="p-4 bg-red-50 border border-red-300 rounded-xl flex items-center justify-between text-red-800 text-xs shadow-xs">
      <div class="flex items-center space-x-2">
        <span>⚠️</span>
        <span class="font-semibold">{{ errorMsg }}</span>
      </div>
      <button @click="errorMsg = ''" class="text-red-600 hover:text-red-900 font-bold">✕</button>
    </div>

    <!-- Filter & Search Toolbar -->
    <div class="bg-white p-4 rounded-xl shadow-sm border border-slate-200 flex flex-col md:flex-row md:items-center justify-between gap-4">
      <div class="flex flex-col sm:flex-row items-center gap-3 flex-1">
        <!-- Search input -->
        <div class="relative w-full sm:w-80">
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Cerca per codice, denominazione, email..."
            class="w-full text-xs pl-9 pr-4 py-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue focus:border-italia-blue transition-colors"
          />
          <svg class="w-4 h-4 text-slate-400 absolute left-3 top-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
          </svg>
        </div>

        <!-- Filter Tab -->
        <div class="flex items-center space-x-1 bg-slate-100 p-1 rounded-lg text-xs font-semibold w-full sm:w-auto">
          <button
            @click="activeTab = 'participating'"
            class="px-3 py-1.5 rounded-md transition-all flex items-center space-x-1.5"
            :class="activeTab === 'participating' ? 'bg-white text-italia-dark shadow-xs font-bold' : 'text-slate-600 hover:text-slate-900'"
          >
            <span>Partecipanti {{ selectedYear }}</span>
            <span class="px-1.5 py-0.2 rounded-full text-[10px] bg-italia-light text-italia-dark">{{ filteredParticipating.length }}</span>
          </button>
          <button
            @click="activeTab = 'available'"
            class="px-3 py-1.5 rounded-md transition-all flex items-center space-x-1.5"
            :class="activeTab === 'available' ? 'bg-white text-italia-dark shadow-xs font-bold' : 'text-slate-600 hover:text-slate-900'"
          >
            <span>Disponibili / Non Incluse</span>
            <span class="px-1.5 py-0.2 rounded-full text-[10px] bg-amber-100 text-amber-800">{{ filteredAvailable.length }}</span>
          </button>
        </div>
      </div>

      <div class="text-xs text-slate-500 font-medium">
        Annualità selezionata: <strong class="text-slate-800">{{ selectedYear }}</strong>
      </div>
    </div>

    <!-- TAB 1: Strutture Partecipanti all'Anno Selezionato -->
    <div v-if="activeTab === 'participating'" class="bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden">
      <div class="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
        <h3 class="text-sm font-bold text-slate-900 flex items-center space-x-2">
          <span>🏛️</span>
          <span>Perimetro Partecipanti — Annualità {{ selectedYear }} ({{ filteredParticipating.length }} su {{ campaignParticipating.length }})</span>
        </h3>
        <span class="text-xs text-slate-500">
          Ogni struttura ha una scheda di valutazione associata al ciclo {{ selectedYear }}.
        </span>
      </div>

      <div class="overflow-x-auto">
        <table class="w-full text-left border-collapse text-xs">
          <thead>
            <tr class="bg-slate-50 text-[10px] font-bold text-slate-500 uppercase border-b border-slate-200">
              <th class="py-3 px-4">Codice</th>
              <th class="py-3 px-4">Denominazione Struttura</th>
              <th class="py-3 px-4">Email Istituzionale</th>
              <th class="py-3 px-4 text-center">Referenti</th>
              <th class="py-3 px-4">Prestazione Erogata</th>
              <th class="py-3 px-4 text-center">Stato Scheda</th>
              <th class="py-3 px-4 text-right">Azioni</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100">
            <tr v-if="loading">
              <td colspan="7" class="py-8 text-center text-slate-400">
                <div class="inline-block animate-spin mr-2">⏳</div> Caricamento strutture in corso...
              </td>
            </tr>
            <tr v-else-if="filteredParticipating.length === 0">
              <td colspan="7" class="py-12 text-center text-slate-400">
                <div class="text-3xl mb-2">📭</div>
                <div class="font-bold text-slate-600">Nessuna struttura inclusa per l'annualità {{ selectedYear }}</div>
                <div class="text-xs text-slate-400 mt-1 max-w-md mx-auto">
                  Puoi importare le strutture dall'anno precedente cliccando su "Importa da Anno Precedente",
                  caricarle tramite file CSV, o includerle dalla sezione "Disponibili / Non Incluse".
                </div>
              </td>
            </tr>
            <tr v-for="item in filteredParticipating" :key="item.department_id" class="hover:bg-slate-50/80 transition-colors">
              <td class="py-3.5 px-4 font-mono font-bold text-slate-700 whitespace-nowrap">
                <span class="px-2 py-0.5 rounded-md bg-slate-100 border border-slate-200 text-[11px]">
                  {{ item.code }}
                </span>
              </td>
              <td class="py-3.5 px-4">
                <div class="font-bold text-slate-900">{{ item.name }}</div>
                <div v-if="item.description" class="text-[11px] text-slate-500 line-clamp-1 mt-0.5">
                  {{ item.description }}
                </div>
              </td>
              <td class="py-3.5 px-4 text-slate-600 whitespace-nowrap">
                <a v-if="item.email" :href="`mailto:${item.email}`" class="text-italia-blue hover:underline">
                  {{ item.email }}
                </a>
                <span v-else class="text-slate-400 italic">Non specificata</span>
              </td>
              <td class="py-3.5 px-4 text-center">
                <router-link
                  :to="`/referenti?department_id=${item.department_id}`"
                  class="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-bold transition-all hover:scale-105"
                  :class="item.referents_count > 0 ? 'bg-blue-50 text-blue-700 border border-blue-200 hover:bg-blue-100 hover:border-blue-400' : 'bg-amber-50 text-amber-700 border border-amber-200 hover:bg-amber-100'"
                  :title="`Gestisci referenti per ${item.department_name}`"
                >
                  <span>👥 {{ item.referents_count }}</span>
                  <span class="text-[9px] opacity-75 font-normal">Gestione ↗</span>
                </router-link>
              </td>
              <td class="py-3.5 px-4">
                <div v-if="item.service_name" class="font-semibold text-slate-800 line-clamp-1 flex items-center gap-1.5" :title="item.service_name">
                  <span class="text-emerald-600 font-bold">✓</span>
                  <span>{{ item.service_name }}</span>
                </div>
                <span v-else class="text-slate-400 italic text-[11px]">Non ancora definita</span>
              </td>
              <td class="py-3.5 px-4 text-center whitespace-nowrap">
                <span
                  class="px-2.5 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider"
                  :class="getStatusBadgeClass(item.status)"
                >
                  {{ formatStatus(item.status) }}
                </span>
                <div v-if="item.progress_percentage > 0" class="text-[10px] text-slate-500 mt-1 font-semibold">
                  Avanzamento: {{ item.progress_percentage }}%
                </div>
              </td>
              <td class="py-3.5 px-4 text-right whitespace-nowrap">
                <div class="flex items-center justify-end space-x-1.5">
                  <!-- Link to evaluation sheet -->
                  <router-link
                    v-if="item.evaluation_id"
                    :to="`/dipartimento/${item.evaluation_id}`"
                    title="Apri scheda di valutazione partecipativa"
                    class="p-1.5 text-italia-blue hover:bg-italia-light rounded-lg transition-colors inline-flex items-center"
                  >
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/>
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"/>
                    </svg>
                  </router-link>

                  <!-- Edit department details -->
                  <button
                    @click="openEditModal(item)"
                    title="Modifica anagrafica struttura"
                    class="p-1.5 text-slate-500 hover:text-slate-800 hover:bg-slate-100 rounded-lg transition-colors inline-flex items-center"
                  >
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"/>
                    </svg>
                  </button>

                  <!-- Exclude from campaign (only if can_remove is true) -->
                  <button
                    v-if="item.can_remove"
                    @click="confirmRemove(item)"
                    title="Escludi questa struttura dall'annualità selezionata"
                    class="p-1.5 text-red-600 hover:bg-red-50 rounded-lg transition-colors inline-flex items-center"
                  >
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/>
                    </svg>
                  </button>
                  <span
                    v-else
                    title="Impossibile escludere: la scheda è già stata avviata o contiene dati istruttori"
                    class="p-1.5 text-slate-300 cursor-not-allowed inline-flex items-center text-[10px]"
                  >
                    🔒
                  </span>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- TAB 2: Strutture Disponibili (Non ancora incluse nell'anno) -->
    <div v-if="activeTab === 'available'" class="bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden">
      <div class="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
        <div>
          <h3 class="text-sm font-bold text-slate-900 flex items-center space-x-2">
            <span>➕</span>
            <span>Strutture Censite ma NON incluse nell'Annualità {{ selectedYear }} ({{ filteredAvailable.length }})</span>
          </h3>
          <p class="text-xs text-slate-500 mt-0.5">
            Questi dipartimenti sono registrati nell'anagrafica generale ma non partecipano alla valutazione per l'anno {{ selectedYear }}.
            Puoi includerli con un clic nel perimetro annuale.
          </p>
        </div>
      </div>

      <div class="overflow-x-auto">
        <table class="w-full text-left border-collapse text-xs">
          <thead>
            <tr class="bg-slate-50 text-[10px] font-bold text-slate-500 uppercase border-b border-slate-200">
              <th class="py-3 px-4">Codice</th>
              <th class="py-3 px-4">Denominazione Struttura</th>
              <th class="py-3 px-4">Email Istituzionale</th>
              <th class="py-3 px-4 text-center">Referenti Censiti</th>
              <th class="py-3 px-4 text-right">Inclusione nel Perimetro</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100">
            <tr v-if="filteredAvailable.length === 0">
              <td colspan="5" class="py-12 text-center text-slate-400">
                <div class="text-3xl mb-2">🎉</div>
                <div class="font-bold text-slate-700">Tutte le strutture censite partecipano all'annualità {{ selectedYear }}</div>
                <div class="text-xs text-slate-400 mt-1">Non ci sono strutture escluse dall'annualità corrente.</div>
              </td>
            </tr>
            <tr v-for="dept in filteredAvailable" :key="dept.id" class="hover:bg-slate-50/80 transition-colors">
              <td class="py-3.5 px-4 font-mono font-bold text-slate-700 whitespace-nowrap">
                <span class="px-2 py-0.5 rounded-md bg-slate-100 border border-slate-200 text-[11px]">
                  {{ dept.code }}
                </span>
              </td>
              <td class="py-3.5 px-4">
                <div class="font-bold text-slate-900">{{ dept.name }}</div>
                <div v-if="dept.description" class="text-[11px] text-slate-500 line-clamp-1 mt-0.5">
                  {{ dept.description }}
                </div>
              </td>
              <td class="py-3.5 px-4 text-slate-600 whitespace-nowrap">
                <a v-if="dept.email" :href="`mailto:${dept.email}`" class="text-italia-blue hover:underline">
                  {{ dept.email }}
                </a>
                <span v-else class="text-slate-400 italic">Non specificata</span>
              </td>
              <td class="py-3.5 px-4 text-center">
                <router-link
                  :to="`/referenti?department_id=${dept.id}`"
                  class="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-bold transition-all hover:scale-105"
                  :class="(dept.referents_count || 0) > 0 ? 'bg-blue-50 text-blue-700 border border-blue-200 hover:bg-blue-100 hover:border-blue-400' : 'bg-amber-50 text-amber-700 border border-amber-200 hover:bg-amber-100'"
                  :title="`Gestisci referenti per ${dept.name}`"
                >
                  <span>👥 {{ dept.referents_count || 0 }}</span>
                  <span class="text-[9px] opacity-75 font-normal">Gestione ↗</span>
                </router-link>
              </td>
              <td class="py-3.5 px-4 text-right whitespace-nowrap">
                <button
                  @click="addDepartmentToPerimeter(dept)"
                  :disabled="actionLoading"
                  class="px-3.5 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold transition-all shadow-xs flex items-center space-x-1.5 ml-auto"
                >
                  <span>+ Includi in {{ selectedYear }}</span>
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- MODAL 1: Inserimento / Modifica Manuale Struttura -->
    <div v-if="manualModal.show" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs">
      <div class="bg-white rounded-2xl shadow-2xl border border-slate-200 max-w-lg w-full overflow-hidden animate-fade-in">
        <div class="bg-gradient-to-r from-italia-blue to-italia-dark px-6 py-4 text-white">
          <h3 class="text-base font-bold flex items-center gap-2">
            <span>🏛️</span>
            <span>{{ manualModal.isEdit ? 'Modifica Anagrafica Struttura' : 'Nuova Struttura Organizzativa' }}</span>
          </h3>
          <p class="text-xs text-blue-100 mt-0.5">
            Dipartimenti, Direzioni, Aree o Uffici dell'Amministrazione
          </p>
        </div>

        <form @submit.prevent="executeManualSubmit" class="p-6 space-y-4">
          <div>
            <label class="block text-xs font-bold text-slate-700 uppercase mb-1">Codice Identificativo *</label>
            <input
              v-model="manualModal.code"
              type="text"
              required
              :disabled="manualModal.isEdit"
              placeholder="Es. AFFARI_GEN, SERVIZI_CITT, AREA_01"
              class="w-full text-xs font-mono font-bold px-3 py-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue disabled:bg-slate-100 disabled:cursor-not-allowed uppercase"
            />
            <p class="text-[11px] text-slate-500 mt-1">Codice univoco del dipartimento o ufficio.</p>
          </div>

          <div>
            <label class="block text-xs font-bold text-slate-700 uppercase mb-1">Denominazione Ufficiale *</label>
            <input
              v-model="manualModal.name"
              type="text"
              required
              placeholder="Es. Dipartimento Servizi al Cittadino"
              class="w-full text-xs font-bold px-3 py-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue"
            />
          </div>

          <div>
            <label class="block text-xs font-bold text-slate-700 uppercase mb-1">Email Istituzionale</label>
            <input
              v-model="manualModal.email"
              type="email"
              placeholder="Es. struttura@ente.example.it"
              class="w-full text-xs px-3 py-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue"
            />
          </div>

          <div>
            <label class="block text-xs font-bold text-slate-700 uppercase mb-1">Descrizione / Missione Istituzionale</label>
            <textarea
              v-model="manualModal.description"
              rows="3"
              placeholder="Breve descrizione delle competenze e dei servizi erogati dalla struttura..."
              class="w-full text-xs px-3 py-2 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue"
            ></textarea>
          </div>

          <!-- Option to include in selected campaign immediately (only for create) -->
          <div v-if="!manualModal.isEdit && selectedCampaign" class="p-3 bg-blue-50/70 border border-blue-200 rounded-xl">
            <label class="flex items-start space-x-2.5 cursor-pointer">
              <input
                type="checkbox"
                v-model="manualModal.includeInCampaign"
                class="mt-0.5 h-4 w-4 text-italia-blue focus:ring-italia-blue border-slate-300 rounded"
              />
              <div class="text-xs">
                <span class="font-bold text-slate-800">Includi immediatamente nell'annualità {{ selectedYear }}</span>
                <p class="text-slate-500 text-[11px] mt-0.5">
                  Verrà creata la scheda di Valutazione Partecipativa con le 5 Fasi pronte per la compilazione da parte dei referenti.
                </p>
              </div>
            </label>
          </div>

          <div class="flex items-center justify-end space-x-3 pt-4 border-t border-slate-100">
            <button
              type="button"
              @click="manualModal.show = false"
              :disabled="actionLoading"
              class="px-4 py-2 text-xs font-bold text-slate-700 hover:bg-slate-100 rounded-lg transition-colors"
            >
              Annulla
            </button>
            <button
              type="submit"
              :disabled="actionLoading"
              class="px-5 py-2 text-xs font-bold text-white bg-italia-blue hover:bg-italia-dark rounded-lg shadow-md transition-all flex items-center space-x-1.5"
            >
              <span v-if="actionLoading">Salvataggio in corso...</span>
              <span v-else>{{ manualModal.isEdit ? 'Salva Modifiche' : 'Registra Struttura' }}</span>
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- MODAL 2: Caricamento File CSV -->
    <div v-if="csvModal.show" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs">
      <div class="bg-white rounded-2xl shadow-2xl border border-slate-200 max-w-xl w-full overflow-hidden animate-fade-in">
        <div class="bg-gradient-to-r from-emerald-600 to-teal-800 px-6 py-4 text-white">
          <h3 class="text-base font-bold flex items-center gap-2">
            <span>📄</span>
            <span>Importazione Massiva Strutture da File CSV</span>
          </h3>
          <p class="text-xs text-emerald-100 mt-0.5">
            Tracciato standard CSV per l'Ente (supporta punto e virgola ';' o virgola ',')
          </p>
        </div>

        <div class="p-6 space-y-4">
          <div class="flex items-center justify-between p-3 bg-slate-50 border border-slate-200 rounded-xl text-xs">
            <div>
              <div class="font-bold text-slate-800">Modello Istituzionale Standard</div>
              <div class="text-[11px] text-slate-500">Colonne previste: codice, denominazione, email, descrizione</div>
            </div>
            <button
              @click="downloadTemplate"
              class="px-3 py-1.5 bg-white border border-slate-300 rounded-lg text-slate-700 hover:bg-slate-100 font-bold text-[11px] shadow-2xs"
            >
              Scarica Template
            </button>
          </div>

          <!-- File selector drop area -->
          <div>
            <label class="block text-xs font-bold text-slate-700 uppercase mb-1">Seleziona File CSV *</label>
            <div
              @dragover.prevent
              @drop.prevent="handleFileDrop"
              class="border-2 border-dashed border-slate-300 rounded-xl p-6 text-center hover:border-italia-blue hover:bg-slate-50/50 transition-colors cursor-pointer"
              @click="$refs.fileInput.click()"
            >
              <input
                ref="fileInput"
                type="file"
                accept=".csv,text/csv"
                class="hidden"
                @change="handleFileSelect"
              />
              <div class="text-2xl mb-1">📁</div>
              <div v-if="csvModal.file" class="text-xs font-bold text-slate-800">
                {{ csvModal.file.name }} ({{ formatFileSize(csvModal.file.size) }})
              </div>
              <div v-else class="text-xs text-slate-600">
                <span class="font-bold text-italia-blue">Clicca per scegliere un file</span> oppure trascinalo qui
              </div>
              <div class="text-[10px] text-slate-400 mt-1">Formato supportato: UTF-8 / UTF-8 con BOM (.csv)</div>
            </div>
          </div>

          <!-- Preview of parsed items if any -->
          <div v-if="csvModal.previewRows.length > 0" class="border border-slate-200 rounded-xl overflow-hidden">
            <div class="bg-slate-50 px-3 py-2 text-[11px] font-bold text-slate-600 uppercase border-b border-slate-200 flex justify-between">
              <span>Anteprima primi record rilevati</span>
              <span>{{ csvModal.previewRows.length }} righe lette</span>
            </div>
            <div class="max-h-40 overflow-y-auto divide-y divide-slate-100 text-xs">
              <div v-for="(row, idx) in csvModal.previewRows" :key="idx" class="p-2.5 flex items-center justify-between">
                <div>
                  <span class="font-mono font-bold text-slate-700 mr-2">[{{ row.code }}]</span>
                  <span class="font-semibold text-slate-900">{{ row.name }}</span>
                </div>
                <span class="text-[11px] text-slate-500">{{ row.email }}</span>
              </div>
            </div>
          </div>

          <!-- Checkbox to associate with selected campaign -->
          <div v-if="selectedCampaign" class="p-3 bg-emerald-50/70 border border-emerald-200 rounded-xl">
            <label class="flex items-start space-x-2.5 cursor-pointer">
              <input
                type="checkbox"
                v-model="csvModal.includeInCampaign"
                class="mt-0.5 h-4 w-4 text-emerald-600 focus:ring-emerald-500 border-slate-300 rounded"
              />
              <div class="text-xs">
                <span class="font-bold text-slate-800">Includi automaticamente nel perimetro di Valutazione {{ selectedYear }}</span>
                <p class="text-slate-500 text-[11px] mt-0.5">
                  Tutte le strutture presenti nel file verranno registrate in anagrafica e inserite nel ciclo annuale {{ selectedYear }}.
                </p>
              </div>
            </label>
          </div>

          <!-- Results Summary if already submitted -->
          <div v-if="csvModal.results" class="p-3.5 bg-slate-50 border border-slate-200 rounded-xl text-xs space-y-2">
            <div class="font-bold text-slate-800 flex items-center space-x-1.5">
              <span>📊</span>
              <span>Esito Elaborazione File CSV</span>
            </div>
            <div class="grid grid-cols-3 gap-2 text-center">
              <div class="bg-white p-2 rounded-lg border border-slate-200">
                <div class="font-black text-emerald-600 text-lg">{{ csvModal.results.created_count }}</div>
                <div class="text-[10px] text-slate-500 uppercase">Nuove Create</div>
              </div>
              <div class="bg-white p-2 rounded-lg border border-slate-200">
                <div class="font-black text-italia-blue text-lg">{{ csvModal.results.updated_count }}</div>
                <div class="text-[10px] text-slate-500 uppercase">Aggiornate</div>
              </div>
              <div class="bg-white p-2 rounded-lg border border-slate-200">
                <div class="font-black text-red-600 text-lg">{{ csvModal.results.errors_count }}</div>
                <div class="text-[10px] text-slate-500 uppercase">Scartate / Errori</div>
              </div>
            </div>

            <div v-if="csvModal.results.errors && csvModal.results.errors.length > 0" class="p-2 bg-red-50 border border-red-200 rounded-lg text-red-700 text-[11px] max-h-24 overflow-y-auto">
              <div class="font-bold mb-1">Dettaglio anomalie riscontrate:</div>
              <ul class="list-disc pl-4 space-y-0.5">
                <li v-for="(err, idx) in csvModal.results.errors" :key="idx">{{ err }}</li>
              </ul>
            </div>
          </div>

          <div class="flex items-center justify-end space-x-3 pt-3 border-t border-slate-100">
            <button
              type="button"
              @click="closeCsvModal"
              :disabled="actionLoading"
              class="px-4 py-2 text-xs font-bold text-slate-700 hover:bg-slate-100 rounded-lg transition-colors"
            >
              {{ csvModal.results ? 'Chiudi' : 'Annulla' }}
            </button>
            <button
              v-if="!csvModal.results"
              type="button"
              @click="executeCsvImport"
              :disabled="!csvModal.file || actionLoading"
              class="px-5 py-2 text-xs font-bold text-white bg-emerald-600 hover:bg-emerald-700 rounded-lg shadow-md transition-all flex items-center space-x-1.5 disabled:opacity-50"
            >
              <span v-if="actionLoading">Elaborazione in corso...</span>
              <span v-else>Importa Dati nel Sistema</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- MODAL 3: Conferma Import da Anno Precedente -->
    <div v-if="copyModal.show" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs">
      <div class="bg-white rounded-2xl shadow-2xl border border-slate-200 max-w-lg w-full overflow-hidden animate-fade-in">
        <div class="bg-gradient-to-r from-italia-blue to-teal-800 px-6 py-4 text-white">
          <h3 class="text-base font-bold flex items-center gap-2">
            <span>📥</span>
            <span>Importa Strutture da Anno Precedente</span>
          </h3>
          <p class="text-xs text-blue-100 mt-0.5">
            Allineamento del perimetro partecipativo per l'annualità {{ selectedYear }}
          </p>
        </div>

        <div class="p-6 space-y-4">
          <p class="text-xs text-slate-700 leading-relaxed">
            Confermi di voler copiare il perimetro delle strutture partecipanti dall'annualità precedente verso l'annualità <strong>{{ selectedYear }}</strong>?
          </p>

          <div class="p-3 bg-blue-50 border border-blue-200 rounded-xl text-blue-900 text-xs space-y-1">
            <div>• Verranno individuate tutte le strutture che hanno partecipato all'anno precedente.</div>
            <div>• Per quelle non ancora presenti in {{ selectedYear }}, verrà creata la scheda di valutazione e le 5 fasi procedimentali.</div>
            <div>• Le schede e le valutazioni già avviate per l'anno {{ selectedYear }} non verranno modificate o cancellate.</div>
          </div>

          <div class="flex items-center justify-end space-x-3 pt-3 border-t border-slate-100">
            <button
              @click="copyModal.show = false"
              :disabled="actionLoading"
              class="px-4 py-2 text-xs font-bold text-slate-700 hover:bg-slate-100 rounded-lg transition-colors"
            >
              Annulla
            </button>
            <button
              @click="executeCopyPrevious"
              :disabled="actionLoading"
              class="px-5 py-2 text-xs font-bold text-white bg-italia-blue hover:bg-italia-dark rounded-lg shadow-md transition-all flex items-center space-x-1.5"
            >
              <span v-if="actionLoading">Importazione in corso...</span>
              <span v-else>Conferma Importazione</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- MODAL 4: Conferma Esclusione Struttura da Annualità -->
    <div v-if="removeModal.show" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs">
      <div class="bg-white rounded-2xl shadow-2xl border border-slate-200 max-w-lg w-full overflow-hidden animate-fade-in">
        <div class="bg-gradient-to-r from-red-600 to-rose-700 px-6 py-4 text-white">
          <h3 class="text-base font-bold flex items-center gap-2">
            <span>🗑️</span>
            <span>Escludi Struttura dall'Annualità {{ selectedYear }}</span>
          </h3>
          <p class="text-xs text-rose-100 mt-0.5">
            Rimozione dal perimetro della Valutazione Partecipativa
          </p>
        </div>

        <div class="p-6 space-y-4">
          <p class="text-xs text-slate-700 leading-relaxed">
            Sei sicuro di voler escludere la struttura <strong>{{ removeModal.item?.name }}</strong> [{{ removeModal.item?.code }}] dal ciclo di valutazione <strong>{{ selectedYear }}</strong>?
          </p>

          <div class="p-3 bg-amber-50 border border-amber-300 rounded-xl text-amber-900 text-xs">
            ⚠️ La struttura rimarrà regolarmente salvata nell'anagrafica generale dell'Ente e potrà essere reinserita in qualsiasi momento.
          </div>

          <div class="flex items-center justify-end space-x-3 pt-3 border-t border-slate-100">
            <button
              @click="removeModal.show = false"
              :disabled="actionLoading"
              class="px-4 py-2 text-xs font-bold text-slate-700 hover:bg-slate-100 rounded-lg transition-colors"
            >
              Annulla
            </button>
            <button
              @click="executeRemove"
              :disabled="actionLoading"
              class="px-5 py-2 text-xs font-bold text-white bg-red-600 hover:bg-red-700 rounded-lg shadow-md transition-all flex items-center space-x-1.5"
            >
              <span v-if="actionLoading">Esclusione in corso...</span>
              <span v-else>Conferma Esclusione</span>
            </button>
          </div>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { api } from '../services/api'
import { useBranding } from '../stores/branding'

const { branding } = useBranding()

const campaigns = ref([])
const selectedCampaignId = ref(null)
const campaignParticipating = ref([])
const availableDepartments = ref([])
const allDepartments = ref([])

const loading = ref(false)
const actionLoading = ref(false)
const successMsg = ref('')
const errorMsg = ref('')
const searchQuery = ref('')
const activeTab = ref('participating')

// Modals
const manualModal = ref({
  show: false,
  isEdit: false,
  id: null,
  code: '',
  name: '',
  email: '',
  description: '',
  includeInCampaign: true
})

const csvModal = ref({
  show: false,
  file: null,
  previewRows: [],
  includeInCampaign: true,
  results: null
})

const copyModal = ref({
  show: false
})

const removeModal = ref({
  show: false,
  item: null
})

const selectedCampaign = computed(() => {
  return campaigns.value.find(c => c.id === selectedCampaignId.value) || null
})

const selectedYear = computed(() => {
  return selectedCampaign.value ? selectedCampaign.value.year : 'N/D'
})

const evaluationsStartedCount = computed(() => {
  return campaignParticipating.value.filter(p => p.status !== 'NON_AVVIATA' || p.progress_percentage > 0 || p.service_name).length
})

const filteredParticipating = computed(() => {
  if (!searchQuery.value) return campaignParticipating.value
  const q = searchQuery.value.toLowerCase().trim()
  return campaignParticipating.value.filter(p => 
    p.code.toLowerCase().includes(q) ||
    p.name.toLowerCase().includes(q) ||
    (p.email && p.email.toLowerCase().includes(q)) ||
    (p.service_name && p.service_name.toLowerCase().includes(q))
  )
})

const filteredAvailable = computed(() => {
  if (!searchQuery.value) return availableDepartments.value
  const q = searchQuery.value.toLowerCase().trim()
  return availableDepartments.value.filter(d => 
    d.code.toLowerCase().includes(q) ||
    d.name.toLowerCase().includes(q) ||
    (d.email && d.email.toLowerCase().includes(q))
  )
})

async function loadCampaigns() {
  try {
    const data = await api.getCampaigns()
    campaigns.value = data || []
    if (campaigns.value.length > 0 && !selectedCampaignId.value) {
      // Pick active campaign or first
      const active = campaigns.value.find(c => c.is_active)
      selectedCampaignId.value = active ? active.id : campaigns.value[0].id
    }
  } catch (err) {
    errorMsg.value = err.message || 'Errore durante il caricamento delle annualità'
  }
}

async function loadData() {
  if (!selectedCampaignId.value) return
  loading.value = true
  try {
    // Load campaign-specific departments and all general departments in parallel
    const [campaignDeptData, deptsData] = await Promise.all([
      api.getCampaignDepartments(selectedCampaignId.value),
      api.getDepartments()
    ])

    campaignParticipating.value = campaignDeptData.participating || []
    availableDepartments.value = campaignDeptData.available || []
    allDepartments.value = deptsData || []
  } catch (err) {
    errorMsg.value = err.message || 'Errore nel caricamento delle strutture per l\'annualità selezionata'
  } finally {
    loading.value = false
  }
}

function onCampaignChange() {
  loadData()
}

// Download CSV template
async function downloadTemplate() {
  try {
    await api.downloadDepartmentsCsvTemplate()
    successMsg.value = 'Template CSV scaricato con successo'
  } catch (err) {
    errorMsg.value = err.message || 'Errore durante il download del template CSV'
  }
}

// Manual Create / Edit
function openCreateModal() {
  manualModal.value = {
    show: true,
    isEdit: false,
    id: null,
    code: '',
    name: '',
    email: '',
    description: '',
    includeInCampaign: true
  }
}

function openEditModal(item) {
  manualModal.value = {
    show: true,
    isEdit: true,
    id: item.department_id,
    code: item.code,
    name: item.name,
    email: item.email || '',
    description: item.description || '',
    includeInCampaign: false
  }
}

async function executeManualSubmit() {
  actionLoading.value = true
  try {
    if (manualModal.value.isEdit) {
      await api.updateDepartment(manualModal.value.id, {
        name: manualModal.value.name,
        email: manualModal.value.email || null,
        description: manualModal.value.description || null
      })
      successMsg.value = `Struttura ${manualModal.value.name} aggiornata con successo.`
    } else {
      const campId = manualModal.value.includeInCampaign ? selectedCampaignId.value : null
      await api.createDepartment({
        code: manualModal.value.code.trim().toUpperCase(),
        name: manualModal.value.name.trim(),
        email: manualModal.value.email ? manualModal.value.email.trim() : null,
        description: manualModal.value.description ? manualModal.value.description.trim() : null
      }, campId)
      successMsg.value = `Nuova struttura ${manualModal.value.name} creata con successo${manualModal.value.includeInCampaign ? ` e inclusa nell'annualità ${selectedYear.value}.` : '.'}`
    }
    manualModal.value.show = false
    await loadData()
  } catch (err) {
    errorMsg.value = err.message || 'Errore durante il salvataggio della struttura'
  } finally {
    actionLoading.value = false
  }
}

// Add available department to perimeter
async function addDepartmentToPerimeter(dept) {
  actionLoading.value = true
  try {
    await api.addDepartmentToCampaign(selectedCampaignId.value, dept.id)
    successMsg.value = `Struttura ${dept.name} inclusa con successo nell'annualità ${selectedYear.value}.`
    await loadData()
  } catch (err) {
    errorMsg.value = err.message || 'Errore durante l\'inclusione della struttura'
  } finally {
    actionLoading.value = false
  }
}

// Remove from campaign
function confirmRemove(item) {
  removeModal.value = {
    show: true,
    item
  }
}

async function executeRemove() {
  if (!removeModal.value.item) return
  actionLoading.value = true
  try {
    await api.removeDepartmentFromCampaign(selectedCampaignId.value, removeModal.value.item.department_id)
    successMsg.value = `Struttura ${removeModal.value.item.name} esclusa dall'annualità ${selectedYear.value}.`
    removeModal.value.show = false
    await loadData()
  } catch (err) {
    errorMsg.value = err.message || 'Errore durante l\'esclusione della struttura'
  } finally {
    actionLoading.value = false
  }
}

// Copy from previous
function openCopyPreviousModal() {
  copyModal.value.show = true
}

async function executeCopyPrevious() {
  actionLoading.value = true
  try {
    const res = await api.copyDepartmentsFromPrevious(selectedCampaignId.value)
    successMsg.value = res.detail || 'Strutture dell\'anno precedente importate con successo.'
    copyModal.value.show = false
    await loadData()
  } catch (err) {
    errorMsg.value = err.message || 'Errore durante l\'importazione da anno precedente'
  } finally {
    actionLoading.value = false
  }
}

// CSV Upload & Parsing
function openCsvModal() {
  csvModal.value = {
    show: true,
    file: null,
    previewRows: [],
    includeInCampaign: true,
    results: null
  }
}

function closeCsvModal() {
  csvModal.value.show = false
  csvModal.value.file = null
  csvModal.value.results = null
  csvModal.value.previewRows = []
}

function handleFileDrop(e) {
  const files = e.dataTransfer.files
  if (files.length > 0) {
    processSelectedCsvFile(files[0])
  }
}

function handleFileSelect(e) {
  const files = e.target.files
  if (files.length > 0) {
    processSelectedCsvFile(files[0])
  }
}

function processSelectedCsvFile(file) {
  csvModal.value.file = file
  csvModal.value.results = null

  // Parse first few lines for preview (supports both multi-column and single-column CSV)
  const reader = new FileReader()
  reader.onload = (e) => {
    const text = e.target.result
    const lines = text.split(/\r?\n/).filter(l => l.trim().length > 0)
    if (lines.length > 0) {
      const hasSemicolon = lines[0].includes(';')
      const hasComma = lines[0].includes(',')
      const delimiter = hasSemicolon ? ';' : (hasComma ? ',' : null)
      const preview = []
      // Skip header
      for (let i = 1; i < Math.min(lines.length, 6); i++) {
        if (!delimiter) {
          const name = lines[i].trim().replace(/^"|"$/g, '')
          if (name) {
            preview.push({
              code: 'AUTO',
              name,
              email: 'Generata automaticamente',
              description: ''
            })
          }
        } else {
          const parts = lines[i].split(delimiter).map(p => p.trim().replace(/^"|"$/g, ''))
          if (parts.length === 1 && parts[0]) {
            preview.push({
              code: 'AUTO',
              name: parts[0],
              email: 'Generata automaticamente',
              description: ''
            })
          } else if (parts.length >= 2 && parts[0] && parts[1]) {
            preview.push({
              code: parts[0],
              name: parts[1],
              email: parts[2] || '',
              description: parts[3] || ''
            })
          }
        }
      }
      csvModal.value.previewRows = preview
    }
  }
  reader.readAsText(file)
}

async function executeCsvImport() {
  if (!csvModal.value.file) return
  actionLoading.value = true
  try {
    const campId = csvModal.value.includeInCampaign ? selectedCampaignId.value : null
    const res = await api.importDepartmentsCsv(csvModal.value.file, campId)
    csvModal.value.results = res
    successMsg.value = `Importazione CSV completata: ${res.created_count} create, ${res.updated_count} aggiornate.`
    await loadData()
  } catch (err) {
    errorMsg.value = err.message || 'Errore durante l\'importazione del file CSV'
  } finally {
    actionLoading.value = false
  }
}

function formatFileSize(bytes) {
  if (bytes < 1024) return bytes + ' B'
  return (bytes / 1024).toFixed(1) + ' KB'
}

function formatStatus(status) {
  switch (status) {
    case 'NON_AVVIATA': return 'Non Avviata'
    case 'IN_COMPILAZIONE': return 'In Compilazione'
    case 'TRASMESSA': return 'Trasmessa'
    default: return status || 'N/D'
  }
}

function getStatusBadgeClass(status) {
  switch (status) {
    case 'NON_AVVIATA': return 'bg-slate-100 text-slate-600 border border-slate-200'
    case 'IN_COMPILAZIONE': return 'bg-amber-100 text-amber-800 border border-amber-300'
    case 'TRASMESSA': return 'bg-emerald-100 text-emerald-800 border border-emerald-300'
    default: return 'bg-slate-100 text-slate-600'
  }
}

onMounted(async () => {
  await loadCampaigns()
  await loadData()
})
</script>
