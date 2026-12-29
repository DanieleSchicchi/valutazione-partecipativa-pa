<template>
  <div class="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
    
    <!-- Top Nav / Back button (if Coordinator) & Campaign Selector -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs font-bold text-slate-500">
      <div v-if="isCoordinator" class="flex items-center space-x-2">
        <router-link to="/dashboard" class="flex items-center space-x-1 hover:text-italia-blue transition-colors">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/>
          </svg>
          <span>Torna al Cruscotto Generale</span>
        </router-link>
        <span>/</span>
        <span class="text-slate-800">{{ evaluation?.department?.name }}</span>
      </div>
      <div v-else class="text-slate-700 font-bold">
        Scheda Dipartimentale di Valutazione Partecipativa
      </div>

      <!-- Campaign / Year selector (Archivio Storico) -->
      <div class="flex items-center space-x-2">
        <label class="text-slate-500 font-semibold">Annualità:</label>
        <select
          v-model="selectedCampaignId"
          @change="onCampaignChange"
          class="text-xs font-bold bg-white border border-slate-300 rounded-lg px-3 py-1.5 text-slate-800 shadow-sm focus:outline-none focus:ring-2 focus:ring-italia-blue"
        >
          <option v-for="c in campaigns" :key="c.id" :value="c.id">
            Anno {{ c.year }} {{ c.is_active ? '(In corso)' : '(Archivio Storico)' }}
          </option>
        </select>
      </div>
    </div>

    <!-- Suspended Campaign Banner (if campaign is suspended) -->
    <div v-if="isSuspendedCampaign" class="p-4 bg-amber-50 border border-amber-300 rounded-xl flex items-start space-x-3 text-amber-900 shadow-sm">
      <div class="text-xl">⏸️</div>
      <div>
        <div class="font-extrabold text-sm">Valutazione Partecipativa SOSPESA — Annualità {{ currentCampaign?.year }}</div>
        <p class="text-xs text-amber-800 mt-0.5">
          La Valutazione Partecipativa per l'anno <strong>{{ currentCampaign?.year }}</strong> è attualmente posta in <strong>sospensione temporanea</strong> dalla Struttura di Coordinamento.
          La scheda è consultabile in sola lettura fino alla riattivazione da parte del Coordinamento.
        </p>
      </div>
    </div>

    <!-- Historical Archive Banner (if inactive campaign) -->
    <div v-else-if="isArchivedCampaign" class="p-4 bg-amber-50 border border-amber-300 rounded-xl flex items-start space-x-3 text-amber-900 shadow-sm">
      <div class="text-xl">📁</div>
      <div>
        <div class="font-extrabold text-sm">Archivio Storico: Annualità {{ currentCampaign?.year }}</div>
        <p class="text-xs text-amber-800 mt-0.5">
          Questa annualità è formalmente conclusa e conservata a scopo di consultazione storica. 
          I dati e la relazione finale sono visualizzabili in <strong>sola lettura</strong> e non possono essere alterati.
        </p>
      </div>
    </div>

    <!-- Submitted / Closed Banner (if active campaign but submitted) -->
    <div v-else-if="evaluation?.is_submitted" class="p-4 bg-emerald-50 border border-emerald-300 rounded-xl flex items-start justify-between gap-4 text-emerald-900 shadow-sm">
      <div class="flex items-start space-x-3">
        <div class="text-xl">✓</div>
        <div>
          <div class="font-extrabold text-sm">Relazione Finale Trasmessa — Valutazione Conclusa</div>
          <p class="text-xs text-emerald-800 mt-0.5">
            La valutazione partecipativa per l'annualità in corso è stata formalmente inviata il 
            <strong>{{ formatDateTime(evaluation?.submitted_at) }}</strong>. La scheda è chiusa in sola lettura.
          </p>
        </div>
      </div>

      <!-- Coordinator action: Reopen evaluation button -->
      <div v-if="isCoordinator">
        <button
          @click="openReopenModal"
          class="px-3.5 py-2 bg-white hover:bg-emerald-100 text-emerald-900 border border-emerald-400 rounded-lg text-xs font-bold shadow-sm transition-colors flex items-center space-x-1.5 shrink-0"
        >
          <svg class="w-4 h-4 text-emerald-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 11V7a4 4 0 118 0m-4 8v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2z"/>
          </svg>
          <span>Riapri Scheda per Modifiche</span>
        </button>
      </div>
    </div>

    <!-- Header Card -->
    <div class="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-6">
      <div class="space-y-1">
        <div class="flex items-center space-x-2">
          <span class="text-xs font-bold px-2 py-0.5 rounded bg-slate-100 border border-slate-200 text-slate-700">
            {{ evaluation?.department?.code }}
          </span>
          <span 
            class="text-xs font-bold px-2.5 py-0.5 rounded-full"
            :class="getStatusBadgeClass(evaluation?.status)"
          >
            {{ getStatusLabel(evaluation?.status) }}
          </span>
        </div>
        <h2 class="text-xl md:text-2xl font-black text-slate-900 leading-snug">
          {{ evaluation?.department?.name }}
        </h2>
        <p class="text-xs text-slate-500">
          Valutazione Partecipativa • Annualità {{ currentCampaign?.year }} • {{ branding.org_name }}
        </p>
      </div>

      <!-- Overall progress gauge & PDF shortcut -->
      <div class="flex items-center space-x-4">
        <div class="bg-slate-50 border border-slate-200 rounded-xl p-4 min-w-[180px] text-center">
          <div class="text-[11px] uppercase tracking-wider font-bold text-slate-500 mb-1">
            Avanzamento Globale
          </div>
          <div class="text-3xl font-black text-italia-dark">
            {{ evaluation?.progress_percentage || 0 }}%
          </div>
          <div class="w-full bg-slate-200 h-2 rounded-full mt-2 overflow-hidden">
            <div 
              class="h-full bg-gradient-to-r from-italia-blue to-emerald-500 rounded-full transition-all duration-500"
              :style="{ width: `${evaluation?.progress_percentage || 0}%` }"
            ></div>
          </div>
        </div>

        <button
          v-if="evaluation"
          @click="handleDownloadPdf"
          :disabled="downloadingPdf"
          title="Scarica la Scheda Ufficiale in formato PDF (Relazione Finale e Sintesi Consolidata)"
          class="p-4 bg-italia-light/40 hover:bg-italia-light border border-italia-blue/30 rounded-xl text-center flex flex-col items-center justify-center transition-colors group cursor-pointer disabled:opacity-50"
        >
          <svg class="w-6 h-6 text-italia-blue group-hover:scale-110 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/>
          </svg>
          <span class="text-[10px] font-extrabold text-italia-dark mt-1">
            {{ downloadingPdf ? 'Generazione...' : 'Scarica Scheda (PDF)' }}
          </span>
        </button>

        <button
          v-if="!isCoordinator"
          @click="isReportModalOpen = true"
          title="Segnala un problema o invia una richiesta di assistenza per la fase in compilazione"
          class="p-4 bg-amber-50/60 hover:bg-amber-100/80 border border-amber-300 rounded-xl text-center flex flex-col items-center justify-center transition-colors group cursor-pointer"
        >
          <span class="text-xl group-hover:scale-110 transition-transform">💬</span>
          <span class="text-[10px] font-extrabold text-amber-900 mt-1">Assistenza</span>
        </button>
      </div>
    </div>

    <!-- Department Referents Contact Cards -->
    <div v-if="departmentReferents.length > 0" class="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm space-y-3">
      <div class="flex items-center justify-between">
        <div class="flex items-center space-x-2">
          <span class="text-sm">👥</span>
          <div>
            <h3 class="text-xs font-bold text-slate-800 uppercase tracking-wider">
              Referenti Dipartimentali Assegnati ({{ departmentReferents.length }})
            </h3>
            <p class="text-[11px] text-slate-500">
              Contatti diretti per la compilazione, il monitoraggio e il coordinamento delle 5 fasi
            </p>
          </div>
        </div>
        <router-link
          v-if="isCoordinator"
          :to="`/referenti?department_id=${evaluation?.department_id}`"
          class="px-3 py-1.5 rounded-lg bg-italia-light text-italia-dark hover:bg-blue-100 text-xs font-bold transition-colors flex items-center space-x-1.5 border border-italia-blue/20"
          title="Gestisci anagrafica e contatti dei referenti per questa struttura"
        >
          <span>⚙️ Gestione Referenti</span>
          <span>→</span>
        </router-link>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
        <div 
          v-for="ref in departmentReferents" 
          :key="ref.id"
          class="p-3 rounded-xl bg-slate-50 border border-slate-200 flex items-start space-x-3"
        >
          <div class="w-8 h-8 rounded-full bg-slate-200 text-slate-700 font-bold text-xs flex items-center justify-center shrink-0">
            {{ getInitials(ref.full_name) }}
          </div>
          <div class="min-w-0 flex-1">
            <div class="font-bold text-xs text-slate-900 truncate">{{ ref.full_name }}</div>
            <div class="text-[11px] text-slate-500 truncate">{{ ref.job_title || 'Referente Dipartimentale' }}</div>
            <div class="mt-1.5 flex flex-wrap items-center gap-x-3 gap-y-1 text-[11px]">
              <a :href="`mailto:${ref.email}`" class="text-italia-blue hover:underline font-mono truncate max-w-[220px]">
                ✉️ {{ ref.email }}
              </a>
              <a v-if="ref.phone" :href="`tel:${ref.phone}`" class="text-slate-700 hover:text-italia-blue font-semibold">
                📞 {{ ref.phone }}
              </a>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Empty state for Coordinator if no referents are registered yet -->
    <div v-else-if="isCoordinator" class="bg-amber-50/80 rounded-2xl p-4 border border-amber-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3 shadow-xs">
      <div class="flex items-center space-x-3">
        <span class="text-xl">⚠️</span>
        <div>
          <div class="text-xs font-bold text-amber-900">Nessun Referente censito per questa struttura</div>
          <div class="text-[11px] text-amber-700">Registra o assegna un referente a questo dipartimento per consentire l'accesso operativo.</div>
        </div>
      </div>
      <router-link
        :to="`/referenti?department_id=${evaluation?.department_id}`"
        class="px-3.5 py-1.5 rounded-lg bg-amber-600 hover:bg-amber-700 text-white text-xs font-bold transition-colors flex items-center space-x-1.5 self-start sm:self-center shadow-xs"
      >
        <span>⚙️ Gestione Referenti (Assegna)</span>
        <span>→</span>
      </router-link>
    </div>

    <!-- Section: Raccomandazioni Metodologiche del Coordinamento per l'Annualità -->
    <div 
      v-if="campaignGuidelinesText || isCoordinator" 
      class="bg-white rounded-2xl p-5 border-l-4 border-l-italia-blue border-y border-r border-slate-200 shadow-sm space-y-3 bg-gradient-to-r from-blue-50/40 via-white to-white"
    >
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div class="flex items-start space-x-3.5">
          <div class="w-10 h-10 rounded-xl bg-italia-blue text-white flex items-center justify-center text-lg shrink-0 shadow-sm">
            📜
          </div>
          <div>
            <div class="flex items-center space-x-2">
              <span class="text-[10px] uppercase font-black tracking-wider px-2 py-0.5 rounded-full bg-blue-100 text-italia-dark border border-blue-200">
                Indirizzo Istruttorio Istituzionale
              </span>
              <span class="text-[11px] font-semibold text-slate-500">
                Annualità {{ currentCampaign?.year || evaluation?.campaign_year }}
              </span>
            </div>
            <h3 class="text-sm font-black text-slate-900 mt-1 flex items-center gap-2">
              <span>Raccomandazioni Metodologiche del Coordinamento per l'Anno {{ currentCampaign?.year || evaluation?.campaign_year }}</span>
            </h3>
            <p class="text-xs text-slate-500">
              Direttive operative, priorità di servizio e raccomandazioni stabilite dalla Struttura di Coordinamento per le 5 Fasi di Valutazione Partecipativa
            </p>
          </div>
        </div>

        <div v-if="isCoordinator" class="shrink-0 flex items-center gap-2">
          <button
            @click="openEditGuidelinesModal"
            class="px-3 py-1.5 rounded-lg bg-white hover:bg-slate-50 text-italia-blue border border-italia-blue/30 text-xs font-bold transition-all shadow-2xs flex items-center space-x-1 cursor-pointer"
          >
            <span>✏️ {{ campaignGuidelinesText ? 'Modifica Raccomandazioni' : '+ Aggiungi Raccomandazioni' }}</span>
          </button>
        </div>
      </div>

      <!-- Content quote box -->
      <div 
        v-if="campaignGuidelinesText"
        class="p-4 rounded-xl bg-slate-50/90 border border-slate-200/80 text-xs text-slate-800 leading-relaxed font-normal whitespace-pre-line shadow-2xs"
      >
        {{ campaignGuidelinesText }}
      </div>
      <div 
        v-else-if="isCoordinator"
        class="p-3 rounded-xl bg-amber-50/60 border border-dashed border-amber-300 text-xs text-amber-800 italic"
      >
        Nessuna raccomandazione metodologica inserita per questa annualità. Clicca su "+ Aggiungi Raccomandazioni" per impostare le direttive visibili ai referenti di tutti i dipartimenti.
      </div>

      <div class="flex items-center justify-between text-[11px] text-slate-500 pt-1 border-t border-slate-100">
        <div class="flex items-center space-x-2">
          <span class="text-italia-blue font-bold">ℹ️ Guida per i Referenti:</span>
          <span>Tutte le 5 Fasi (dalla scelta prestazione alla restituzione) devono essere sviluppate in aderenza a tali raccomandazioni.</span>
        </div>
      </div>
    </div>

    <!-- Section: Service Name (Prestazione Erogata Sottoposta) -->
    <div 
      v-if="isServiceConfirmed"
      class="bg-white rounded-2xl p-5 border border-emerald-300 bg-gradient-to-r from-emerald-50/70 via-teal-50/30 to-white shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4"
    >
      <div class="flex items-start space-x-3.5">
        <div class="w-10 h-10 rounded-xl bg-emerald-600 text-white flex items-center justify-center text-lg shrink-0 shadow-sm">
          🔒
        </div>
        <div>
          <div class="flex items-center space-x-2">
            <span class="text-[10px] uppercase font-black tracking-wider px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 border border-emerald-300">
              Prestazione Cristallizzata
            </span>
            <span v-if="evaluation?.service_confirmed_at" class="text-[11px] text-slate-500">
              Confermata il {{ formatDate(evaluation.service_confirmed_at) }}
            </span>
          </div>
          <h3 class="text-base font-extrabold text-slate-900 mt-1">
            «{{ evaluation?.service_name }}»
          </h3>
          <p v-if="evaluation?.service_description" class="text-xs text-slate-600">
            Ufficio / Servizio competente: <strong>{{ evaluation?.service_description }}</strong>
          </p>
          <p class="text-[11px] text-slate-500 mt-0.5">
            L'intero processo di Valutazione Partecipativa (fasi 1-5, focus group e customer satisfaction) è focalizzato su questa prestazione.
          </p>
        </div>
      </div>

      <!-- Coordinator action buttons -->
      <div v-if="isCoordinator" class="flex sm:flex-col gap-2 shrink-0">
        <button
          @click="openCoordEditServiceModal"
          class="px-3.5 py-1.5 bg-amber-500 hover:bg-amber-600 text-white rounded-lg text-xs font-bold shadow-xs flex items-center justify-center space-x-1"
        >
          <span>✏️</span>
          <span>Rettifica Coordinamento</span>
        </button>
        <button
          @click="openUnlockServiceModal"
          class="px-3.5 py-1.5 bg-white hover:bg-slate-50 border border-slate-300 text-slate-700 rounded-lg text-xs font-bold shadow-2xs flex items-center justify-center space-x-1"
        >
          <span>🔓</span>
          <span>Sblocca Prestazione</span>
        </button>
      </div>
    </div>

    <div 
      v-else
      class="bg-white rounded-2xl p-5 border border-amber-300 bg-amber-50/50 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4"
    >
      <div class="flex items-start space-x-3.5">
        <div class="w-10 h-10 rounded-xl bg-amber-500 text-white flex items-center justify-center text-lg shrink-0 shadow-sm">
          🎯
        </div>
        <div>
          <div class="text-[10px] uppercase font-black tracking-wider px-2 py-0.5 rounded-full bg-amber-100 text-amber-800 border border-amber-200 inline-block">
            Fase 1 — Prestazione da Definire
          </div>
          <h3 class="text-sm font-black text-slate-900 mt-1">
            Seleziona e Conferma la Prestazione Erogata da Sottoporre a Valutazione
          </h3>
          <p class="text-xs text-slate-600 mt-0.5">
            La scelta della prestazione è il primo adempimento obbligatorio (Fase 1): una volta confermata tramite il tasto dedicato, verrà cristallizzata e non sarà più modificabile dai referenti.
          </p>
        </div>
      </div>

      <button
        v-if="currentPhaseNumber !== 1"
        @click="onSelectPhase(1)"
        class="px-4 py-2 bg-italia-blue hover:bg-italia-dark text-white rounded-lg text-xs font-bold transition-all shrink-0 shadow-sm"
      >
        Vai a Fase 1 →
      </button>
    </div>

    <!-- 5 PHASES COMPILATION -->
    <div class="space-y-6">
      <!-- 5 Phases Stepper -->
      <PhaseStepper
        :phases="evaluation?.phases || []"
        :progress-percentage="evaluation?.progress_percentage || 0"
        :selected-phase="currentPhaseNumber"
        :is-service-confirmed="isServiceConfirmed"
        @select-phase="onSelectPhase"
      />

      <!-- Active Phase Editor Box -->
      <div class="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
        <!-- Phase Header Bar -->
        <div class="bg-slate-50 px-6 py-4 border-b border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <div class="text-[11px] uppercase font-bold tracking-wider text-italia-blue">
              Fase {{ currentPhaseNumber }} di 5
            </div>
            <h4 class="text-base font-extrabold text-slate-900">
              {{ activePhaseMeta.title }}
            </h4>
          </div>

          <!-- Status selector -->
          <div class="flex items-center space-x-2">
            <label class="text-xs font-bold text-slate-600">Stato Fase:</label>
            <select 
              v-model="currentPhaseStatus"
              :disabled="isReadOnly"
              class="text-xs font-semibold border border-slate-300 rounded-lg px-3 py-1.5 bg-white text-slate-800 focus:outline-none focus:ring-2 focus:ring-italia-blue shadow-sm disabled:bg-slate-100"
            >
              <option value="NON_AVVIATA">⚪ Non avviata</option>
              <option value="IN_CORSO">🟡 In corso</option>
              <option value="COMPLETATA">🟢 Completata</option>
            </select>
          </div>
        </div>

        <!-- Phase Guidelines / Coordination instructions -->
        <div class="px-6 py-3.5 bg-italia-light/40 border-b border-italia-blue/20 flex items-start space-x-3 text-xs text-italia-dark leading-relaxed">
          <svg class="w-5 h-5 text-italia-blue shrink-0 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
          </svg>
          <div>
            <span class="font-bold">Istruzioni operative di compilazione:</span>
            {{ activePhaseMeta.guide }}
          </div>
        </div>

        <!-- Contextual Phase 1: Prestazione selection & confirmation block -->
        <div v-if="currentPhaseNumber === 1" class="px-6 pt-6">
          <!-- State A: Not confirmed yet -->
          <div v-if="!isServiceConfirmed" class="p-5 bg-gradient-to-r from-blue-50/80 to-indigo-50/50 border border-blue-200 rounded-2xl space-y-4">
            <div class="flex items-start justify-between gap-3">
              <div>
                <h4 class="text-xs font-black text-slate-900 uppercase tracking-wider flex items-center gap-2">
                  <span>🎯</span>
                  <span>Scelta della Prestazione Erogata da Sottoporre a Valutazione</span>
                </h4>
                <p class="text-xs text-slate-600 mt-0.5">
                  Indica la specifica prestazione o servizio pubblico erogato dal Dipartimento verso cittadini o imprese.
                </p>
              </div>
              <span class="text-[10px] font-bold px-2.5 py-0.5 rounded-full bg-amber-100 text-amber-800 border border-amber-300 shrink-0">
                In attesa di conferma
              </span>
            </div>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
                  Denominazione della Prestazione / Servizio *
                </label>
                <input
                  ref="serviceNameInputRef"
                  v-model="serviceName"
                  :disabled="isServiceReadOnly"
                  @input="serviceModified = true"
                  type="text"
                  placeholder="es. Rilascio e rinnovo esenzione ticket sanitario, Concessioni demaniali..."
                  class="w-full text-sm font-bold px-3.5 py-2.5 rounded-lg border border-slate-300 bg-white focus:outline-none focus:ring-2 focus:ring-italia-blue focus:border-italia-blue shadow-2xs"
                />
              </div>

              <div>
                <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
                  Ufficio / Servizio Competente
                </label>
                <input
                  v-model="serviceDescription"
                  :disabled="isServiceReadOnly"
                  @input="serviceModified = true"
                  type="text"
                  placeholder="es. Servizio 3 - Area Sanitaria e Farmaceutica"
                  class="w-full text-sm font-semibold px-3.5 py-2.5 rounded-lg border border-slate-300 bg-white focus:outline-none focus:ring-2 focus:ring-italia-blue focus:border-italia-blue shadow-2xs"
                />
              </div>
            </div>

            <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pt-3 border-t border-blue-200/80">
              <div class="text-[11px] text-slate-600 leading-relaxed">
                ℹ️ Cliccando su <strong>"Conferma prestazione erogata"</strong>, la prestazione scelta verrà <strong>cristallizzata</strong> e non potrà più essere modificata dai referenti. Su di essa si focalizzerà tutto il processo di Valutazione Partecipativa.
              </div>

              <div class="flex items-center space-x-2 shrink-0">
                <button
                  v-if="serviceModified && !isServiceReadOnly"
                  @click="saveServiceName"
                  :disabled="serviceSaving"
                  class="px-3.5 py-2 bg-white hover:bg-slate-100 text-slate-700 rounded-lg text-xs font-bold transition-all border border-slate-300 shadow-2xs"
                >
                  {{ serviceSaving ? 'Salvataggio...' : 'Salva Bozza' }}
                </button>

                <button
                  v-if="!isServiceReadOnly"
                  @click="openConfirmServiceModal"
                  :disabled="confirmingService"
                  class="px-5 py-2.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg text-xs font-black shadow-md hover:shadow-lg transition-all flex items-center space-x-1.5 cursor-pointer disabled:opacity-50"
                >
                  <span>🔒</span>
                  <span>Conferma prestazione erogata</span>
                </button>
              </div>
            </div>
          </div>

          <!-- State B: Confirmed and Crystallized -->
          <div v-else class="p-5 bg-gradient-to-r from-emerald-50/90 to-teal-50/50 border border-emerald-300 rounded-2xl flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-2xs">
            <div class="flex items-start space-x-3.5">
              <span class="text-2xl shrink-0 mt-0.5">🔒</span>
              <div>
                <div class="flex items-center space-x-2">
                  <span class="text-xs font-black text-emerald-950 uppercase tracking-wider">
                    Prestazione Erogata Cristallizzata e Confermata
                  </span>
                  <span class="text-[10px] bg-emerald-200 text-emerald-900 px-2 py-0.5 rounded-full font-bold">
                    Definitiva
                  </span>
                </div>
                <div class="text-base font-black text-slate-900 mt-1">
                  «{{ evaluation?.service_name }}»
                </div>
                <div v-if="evaluation?.service_description" class="text-xs text-slate-600 mt-0.5">
                  Ufficio/Servizio: <strong>{{ evaluation?.service_description }}</strong>
                </div>
                <p class="text-[11px] text-slate-600 mt-1.5 leading-relaxed">
                  Confermata <span v-if="evaluation?.service_confirmed_at">il {{ formatDate(evaluation.service_confirmed_at) }}</span>
                  <span v-if="evaluation?.service_confirmed_by_user_name"> da {{ evaluation.service_confirmed_by_user_name }}</span>.
                  Questo dato costituisce il perimetro unico e vincolante su cui si focalizzano tutte le 5 fasi della Valutazione Partecipativa.
                  <span v-if="!isCoordinator" class="block font-bold text-slate-700 mt-0.5">
                    Modificabile esclusivamente previa richiesta alla Struttura di Coordinamento.
                  </span>
                </p>
              </div>
            </div>

            <div v-if="isCoordinator" class="flex sm:flex-col gap-2 shrink-0">
              <button
                @click="openCoordEditServiceModal"
                class="px-3.5 py-1.5 bg-amber-500 hover:bg-amber-600 text-white rounded-lg text-xs font-bold shadow-xs flex items-center justify-center space-x-1"
              >
                <span>✏️</span>
                <span>Rettifica Coordinamento</span>
              </button>
              <button
                @click="openUnlockServiceModal"
                class="px-3.5 py-1.5 bg-white hover:bg-slate-50 border border-slate-300 text-slate-700 rounded-lg text-xs font-bold shadow-2xs flex items-center justify-center space-x-1"
              >
                <span>🔓</span>
                <span>Sblocca Prestazione</span>
              </button>
            </div>
          </div>
        </div>

        <!-- Contextual pill for Phases 2..5 -->
        <div v-if="currentPhaseNumber > 1 && evaluation?.service_name" class="px-6 pt-4">
          <div class="px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-xl flex items-center justify-between text-xs text-slate-700 shadow-2xs">
            <div class="flex items-center space-x-2">
              <span class="text-sm">🎯</span>
              <span>Prestazione oggetto di valutazione:</span>
              <strong class="text-italia-dark font-black">«{{ evaluation?.service_name }}»</strong>
            </div>
            <span v-if="isServiceConfirmed" class="text-[10px] text-emerald-800 bg-emerald-100 border border-emerald-300 px-2 py-0.5 rounded-full font-bold flex items-center gap-1">
              <span>🔒</span>
              <span>Cristallizzata</span>
            </span>
          </div>
        </div>

        <!-- Editor Textarea -->
        <div class="p-6 space-y-4">
          <div>
            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-2">
              <span v-if="currentPhaseNumber === 1">
                Motivazioni della scelta, destinatari ed inquadramento procedimentale della prestazione
              </span>
              <span v-else>
                Descrizione dell'operato svolto dal Dipartimento per la Fase {{ currentPhaseNumber }}
              </span>
            </label>
            <textarea
              v-model="currentPhaseContent"
              :disabled="isReadOnly"
              rows="8"
              placeholder="Descrivi dettagliatamente le attività svolte dal dipartimento, le azioni intraprese, gli stakeholder o i risultati..."
              class="w-full text-sm rounded-xl border border-slate-300 p-4 focus:outline-none focus:ring-2 focus:ring-italia-blue focus:border-italia-blue leading-relaxed font-sans disabled:bg-slate-100 disabled:text-slate-600"
            ></textarea>
          </div>

          <!-- Phase Attachments / Documentazione probatoria di supporto (Attualmente nascosto) -->
          <div v-if="showAttachments" class="mt-4 pt-4 border-t border-slate-200 space-y-3">
            <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <div>
                <h5 class="text-xs font-bold text-slate-800 uppercase tracking-wider flex items-center gap-1.5">
                  <span>📎</span>
                  <span>Allegati e Documentazione di Supporto — Fase {{ currentPhaseNumber }}</span>
                  <span class="text-[11px] font-normal text-slate-500 lowercase">
                    ({{ currentPhaseAttachments.length }} {{ currentPhaseAttachments.length === 1 ? 'documento' : 'documenti' }})
                  </span>
                </h5>
                <p class="text-[11px] text-slate-500 mt-0.5">
                  Carica verbali di focus group, esiti questionari, report o atti a supporto delle attività dichiarate per questa fase.
                </p>
              </div>

              <!-- Upload button (if not read-only) -->
              <div v-if="!isReadOnly" class="shrink-0">
                <input
                  ref="fileInput"
                  type="file"
                  class="hidden"
                  accept=".pdf,.p7m,.doc,.docx,.xls,.xlsx,.odt,.ods,.png,.jpg,.jpeg"
                  @change="handleFileUpload"
                />
                <button
                  type="button"
                  @click="triggerFileInput"
                  :disabled="uploadingAttachment"
                  class="px-3.5 py-1.5 bg-slate-100 hover:bg-slate-200 text-slate-700 border border-slate-300 rounded-lg text-xs font-bold transition-colors flex items-center space-x-1.5 cursor-pointer disabled:opacity-50"
                >
                  <svg class="w-4 h-4 text-italia-blue" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12"/>
                  </svg>
                  <span>{{ uploadingAttachment ? 'Caricamento in corso...' : 'Carica Allegato' }}</span>
                </button>
              </div>
            </div>

            <!-- Upload error message banner -->
            <div v-if="attachmentError" class="p-2.5 bg-rose-50 border border-rose-200 text-rose-800 text-xs rounded-lg flex items-center justify-between">
              <div class="flex items-center space-x-2">
                <span>⚠️</span>
                <span>{{ attachmentError }}</span>
              </div>
              <button @click="attachmentError = ''" class="text-rose-600 hover:text-rose-900 font-bold ml-2">✕</button>
            </div>

            <!-- Attachment List -->
            <div v-if="currentPhaseAttachments.length > 0" class="divide-y divide-slate-100 border border-slate-200 rounded-xl bg-slate-50/60 overflow-hidden">
              <div
                v-for="att in currentPhaseAttachments"
                :key="att.id"
                class="p-3 flex items-center justify-between gap-3 hover:bg-white transition-colors"
              >
                <div class="flex items-center space-x-3 min-w-0">
                  <span class="text-xl shrink-0">{{ getFileIcon(att.original_filename) }}</span>
                  <div class="min-w-0">
                    <div class="text-xs font-bold text-slate-800 truncate" :title="att.original_filename">
                      {{ att.original_filename }}
                    </div>
                    <div class="text-[10px] text-slate-500 flex items-center space-x-2 mt-0.5">
                      <span>{{ formatFileSize(att.file_size) }}</span>
                      <span>•</span>
                      <span>Caricato il {{ formatDate(att.created_at) }}</span>
                      <span v-if="att.uploaded_by_name">• da {{ att.uploaded_by_name }}</span>
                    </div>
                  </div>
                </div>

                <div class="flex items-center space-x-2 shrink-0">
                  <button
                    @click="handleDownloadAttachment(att)"
                    title="Scarica documento"
                    class="p-1.5 text-italia-blue hover:bg-blue-50 rounded-lg transition-colors cursor-pointer"
                  >
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/>
                    </svg>
                  </button>
                  <button
                    v-if="!isReadOnly"
                    @click="handleDeleteAttachment(att)"
                    title="Elimina allegato"
                    class="p-1.5 text-rose-600 hover:bg-rose-50 rounded-lg transition-colors cursor-pointer"
                  >
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/>
                    </svg>
                  </button>
                </div>
              </div>
            </div>

            <div v-else class="p-3 border border-dashed border-slate-300 rounded-xl bg-slate-50/50 text-center text-xs text-slate-500">
              Nessun documento o verbale allegato per la Fase {{ currentPhaseNumber }}.
              <span v-if="!isReadOnly" class="block text-[11px] text-slate-400 mt-0.5">
                Formati supportati: PDF, P7M, Word, Excel, OpenDocument, Immagini (max 15 MB).
              </span>
            </div>
          </div>

          <!-- Feedback & Save Bar -->
          <div class="flex flex-col sm:flex-row items-center justify-between gap-3 pt-2">
            <div class="flex items-center space-x-3 text-xs text-slate-500">
              <span v-if="activePhase?.updated_at">
                Ultimo aggiornamento registrato: {{ formatDate(activePhase.updated_at) }}
              </span>
              <!-- Autosave Badge -->
              <span v-if="autosaveStatus === 'pending'" class="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-medium bg-amber-50 text-amber-700 border border-amber-200">
                ✏️ Modifiche non salvate (salvataggio automatico a breve...)
              </span>
              <span v-else-if="autosaveStatus === 'saving'" class="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-medium bg-blue-50 text-blue-700 border border-blue-200 animate-pulse">
                ⏳ Salvataggio bozza automatico...
              </span>
              <span v-else-if="autosaveStatus === 'saved'" class="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-medium bg-emerald-50 text-emerald-700 border border-emerald-200">
                ✓ Bozza salvata automaticamente alle {{ lastAutosavedAt }}
              </span>
            </div>

            <div class="flex items-center space-x-3 w-full sm:w-auto justify-end">
              <button
                @click="openNotes"
                class="px-4 py-2 border border-slate-300 hover:bg-slate-50 text-slate-700 rounded-lg text-xs font-bold transition-colors flex items-center space-x-1.5"
              >
                <svg class="w-4 h-4 text-italia-blue" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z"/>
                </svg>
                <span>Note & Feedback ({{ evaluation?.notes?.length || 0 }})</span>
              </button>

              <button
                v-if="!isReadOnly"
                @click="saveCurrentPhase"
                :disabled="savingPhase"
                class="px-6 py-2 bg-italia-blue hover:bg-italia-dark text-white rounded-lg text-xs font-extrabold transition-colors shadow-md disabled:opacity-50 flex items-center space-x-1.5"
              >
                <span>{{ savingPhase ? 'Salvataggio in corso...' : 'Salva Operato Fase' }}</span>
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/>
                </svg>
              </button>
            </div>
          </div>

          <!-- Success notification banner -->
          <div v-if="saveSuccess" class="p-3 bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs rounded-lg flex items-center space-x-2">
            <svg class="w-4 h-4 text-emerald-600 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
            </svg>
            <span class="font-bold">Fase {{ currentPhaseNumber }} salvata con successo! L'avanzamento complessivo è stato aggiornato.</span>
          </div>
        </div>
      </div>

      <!-- Compact Institutional Bar: Automatic PDF Report Download & Final Closure -->
      <div class="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 flex flex-col md:flex-row md:items-center justify-between gap-5">
        <div class="space-y-1">
          <div class="flex items-center space-x-2">
            <span class="text-xs font-extrabold uppercase tracking-wider text-italia-blue">
              Documento Ufficiale P.A. • Annualità {{ currentCampaign?.year }}
            </span>
          </div>
          <h3 class="text-base font-extrabold text-slate-900">
            Relazione Finale e Sintesi Consolidata (PDF Unico)
          </h3>
          <p class="text-xs text-slate-500 max-w-2xl leading-relaxed">
            Il documento viene generato automaticamente in un unico file PDF istituzionale contestualizzato per la Pubblica Amministrazione, riportando fedelmente i contenuti inseriti nelle 5 fasi e le firme dei referenti della struttura.
          </p>
        </div>

        <div class="flex flex-wrap items-center gap-3 shrink-0">
          <!-- Direct Single PDF Download -->
          <button
            v-if="evaluation"
            @click="handleDownloadPdf"
            :disabled="downloadingPdf"
            title="Scarica la Scheda Ufficiale in formato PDF (Relazione Finale e Sintesi Consolidata)"
            class="px-4 py-2.5 bg-italia-light hover:bg-blue-100 text-italia-dark border border-italia-blue/30 rounded-lg text-xs font-extrabold transition-colors flex items-center space-x-2 cursor-pointer disabled:opacity-50"
          >
            <svg class="w-4 h-4 text-italia-blue" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/>
            </svg>
            <span>{{ downloadingPdf ? 'Generazione PDF...' : 'Scarica Scheda (PDF)' }}</span>
          </button>

          <!-- Submit Final Report & Close Evaluation -->
          <button
            v-if="!isReadOnly"
            @click="openSubmitConfirmation"
            :disabled="submittingReport"
            class="px-5 py-2.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg text-xs font-extrabold transition-colors shadow-md disabled:opacity-50 flex items-center space-x-2 cursor-pointer"
          >
            <span>{{ submittingReport ? 'Trasmissione...' : 'Invia Relazione e Chiudi Valutazione' }}</span>
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
            </svg>
          </button>
        </div>
      </div>
    </div>

    <!-- Notes Modal -->
    <CoordinationNotesModal
      :is-open="isNotesModalOpen"
      :evaluation-id="evaluation?.id"
      :department-name="evaluation?.department?.name"
      :notes="evaluation?.notes || []"
      @close="isNotesModalOpen = false"
      @note-added="onNoteAdded"
      @note-updated="onNoteUpdated"
    />

    <!-- Submit Confirmation Modal -->
    <div v-if="isSubmitModalOpen" class="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4">
      <div class="bg-white rounded-2xl shadow-2xl max-w-lg w-full p-6 space-y-4">
        <div class="w-12 h-12 rounded-full bg-emerald-100 text-emerald-700 mx-auto flex items-center justify-center text-xl">
          ✓
        </div>
        <div class="text-center">
          <h3 class="text-base font-extrabold text-slate-900">
            Conferma Trasmissione e Chiusura Annuale
          </h3>
          <p class="text-xs text-slate-600 mt-2 leading-relaxed">
            Stai per trasmettere formalmente la <strong>Relazione Finale</strong> per
            <strong>{{ evaluation?.department?.name }}</strong> alla Struttura di Coordinamento.
            <br><br>
            Una volta inviata, la valutazione per l'annualità corrente sarà contrassegnata come 
            <strong>CONCLUSA</strong> e la scheda passerà in sola lettura.
          </p>
        </div>

        <div class="flex items-center justify-end space-x-3 pt-3 border-t border-slate-200">
          <button
            @click="isSubmitModalOpen = false"
            class="px-4 py-2 text-xs font-bold text-slate-600 hover:bg-slate-100 rounded-lg transition-colors"
          >
            Annulla
          </button>
          <button
            @click="confirmSubmitEvaluation"
            class="px-5 py-2 text-xs font-extrabold text-white bg-emerald-600 hover:bg-emerald-700 rounded-lg transition-colors shadow-md"
          >
            Sì, Trasmetti Relazione
          </button>
        </div>
      </div>
    </div>

    <!-- Coordinator Reopen Modal -->
    <div v-if="isReopenModalOpen" class="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4">
      <div class="bg-white rounded-2xl shadow-2xl max-w-lg w-full p-6 space-y-4">
        <div class="w-12 h-12 rounded-full bg-amber-100 text-amber-700 mx-auto flex items-center justify-center text-xl">
          🔓
        </div>
        <div class="text-center">
          <h3 class="text-base font-extrabold text-slate-900">
            Riapertura Scheda di Valutazione
          </h3>
          <p class="text-xs text-slate-600 mt-1">
            Riaprendo la scheda, il referente del <strong>{{ evaluation?.department?.name }}</strong> potrà effettuare le modifiche richieste e procedere a una nuova trasmissione.
          </p>
        </div>

        <div>
          <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
            Motivazione / Note per il Referente (facoltativa)
          </label>
          <textarea
            v-model="reopenReason"
            rows="3"
            placeholder="es. Si riapre la scheda su richiesta del referente per integrare le risultanze del focus group..."
            class="w-full text-xs rounded-lg border border-slate-300 p-2.5 focus:outline-none focus:ring-2 focus:ring-italia-blue resize-none"
          ></textarea>
        </div>

        <div class="flex items-center justify-end space-x-3 pt-3 border-t border-slate-200">
          <button
            @click="isReopenModalOpen = false"
            class="px-4 py-2 text-xs font-bold text-slate-600 hover:bg-slate-100 rounded-lg transition-colors"
          >
            Annulla
          </button>
          <button
            @click="confirmReopenEvaluation"
            class="px-5 py-2 text-xs font-extrabold text-white bg-amber-600 hover:bg-amber-700 rounded-lg transition-colors shadow-md"
          >
            Conferma Riapertura
          </button>
        </div>
      </div>
    </div>

    <!-- Support Ticket Modal -->
    <SupportReportModal
      :is-open="isReportModalOpen"
      :initial-phase="currentPhaseNumber"
      @close="isReportModalOpen = false"
    />

    <!-- Modal: Conferma e Cristallizzazione Prestazione Erogata -->
    <div v-if="isConfirmServiceModalOpen" class="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4">
      <div class="bg-white rounded-2xl shadow-2xl max-w-lg w-full overflow-hidden animate-fade-in border border-slate-200">
        <div class="bg-gradient-to-r from-emerald-600 to-teal-700 px-6 py-4 text-white">
          <h3 class="text-base font-bold flex items-center gap-2">
            <span>🔒</span>
            <span>Conferma e Cristallizzazione Prestazione Erogata</span>
          </h3>
          <p class="text-xs text-emerald-100 mt-0.5">
            Fase 1 • Valutazione Partecipativa - {{ branding.org_name }}
          </p>
        </div>

        <div class="p-6 space-y-4">
          <p class="text-xs text-slate-700 leading-relaxed">
            Stai per confermare e cristallizzare la prestazione erogata per il <strong>{{ evaluation?.department?.name }}</strong>:
          </p>

          <div class="p-4 bg-emerald-50 border border-emerald-200 rounded-xl space-y-1 text-xs">
            <div class="text-[10px] uppercase font-bold text-emerald-800">Denominazione Prestazione Scelta:</div>
            <div class="text-sm font-black text-emerald-950">«{{ serviceName }}»</div>
            <div v-if="serviceDescription" class="text-slate-600 text-[11px] pt-1">
              Ufficio / Servizio competente: <strong>{{ serviceDescription }}</strong>
            </div>
          </div>

          <div class="p-3 bg-amber-50 border border-amber-300 rounded-xl text-amber-900 text-xs space-y-1.5">
            <div class="font-bold flex items-center gap-1.5">
              <span>⚠️</span>
              <span>Effetto Vincolante dell'Azione:</span>
            </div>
            <ul class="list-disc list-inside space-y-1 text-[11px] leading-relaxed">
              <li>Una volta confermata, la prestazione <strong>non potrà più essere modificata dai referenti</strong>.</li>
              <li>L'intero percorso di Valutazione Partecipativa (fasi 1-5, focus group e customer satisfaction) si focalizzerà su questa prestazione.</li>
              <li>Tale dato potrà essere modificato o rettificato <strong>esclusivamente dalla Struttura di Coordinamento</strong>.</li>
            </ul>
          </div>

          <div class="flex items-center justify-end space-x-3 pt-3 border-t border-slate-100">
            <button
              @click="isConfirmServiceModalOpen = false"
              :disabled="confirmingService"
              class="px-4 py-2 text-xs font-bold text-slate-600 hover:bg-slate-100 rounded-lg transition-colors"
            >
              Annulla
            </button>
            <button
              @click="executeConfirmService"
              :disabled="confirmingService"
              class="px-5 py-2 text-xs font-extrabold text-white bg-emerald-600 hover:bg-emerald-700 rounded-lg transition-all shadow-md flex items-center space-x-1.5 cursor-pointer"
            >
              <span v-if="confirmingService">Cristallizzazione in corso...</span>
              <span v-else>Sì, Conferma e Cristallizza Prestazione</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Modal: Rettifica Prestazione (Solo Coordinamento) -->
    <div v-if="isCoordEditServiceModalOpen" class="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4">
      <div class="bg-white rounded-2xl shadow-2xl max-w-lg w-full overflow-hidden animate-fade-in border border-slate-200">
        <div class="bg-gradient-to-r from-amber-600 to-amber-700 px-6 py-4 text-white">
          <h3 class="text-base font-bold flex items-center gap-2">
            <span>✏️</span>
            <span>Rettifica Prestazione Erogata — Coordinamento</span>
          </h3>
          <p class="text-xs text-amber-100 mt-0.5">
            Intervento amministrativo riservato alla Struttura di Coordinamento
          </p>
        </div>

        <form @submit.prevent="executeCoordEditService" class="p-6 space-y-4">
          <p class="text-xs text-slate-600">
            Modifica della prestazione erogata per il <strong>{{ evaluation?.department?.name }}</strong>. La modifica verrà tracciata nell'Audit Log istituzionale.
          </p>

          <div>
            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
              Denominazione Prestazione *
            </label>
            <input
              v-model="coordServiceName"
              type="text"
              required
              class="w-full text-sm font-semibold p-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-amber-500 bg-white"
            />
          </div>

          <div>
            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1">
              Ufficio / Servizio Competente
            </label>
            <input
              v-model="coordServiceDescription"
              type="text"
              class="w-full text-sm font-semibold p-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-amber-500 bg-white"
            />
          </div>

          <div class="flex items-center justify-end space-x-3 pt-3 border-t border-slate-100">
            <button
              type="button"
              @click="isCoordEditServiceModalOpen = false"
              :disabled="coordSavingService"
              class="px-4 py-2 text-xs font-bold text-slate-600 hover:bg-slate-100 rounded-lg transition-colors"
            >
              Annulla
            </button>
            <button
              type="submit"
              :disabled="coordSavingService"
              class="px-5 py-2 text-xs font-extrabold text-white bg-amber-600 hover:bg-amber-700 rounded-lg transition-all shadow-md flex items-center space-x-1.5 cursor-pointer"
            >
              <span v-if="coordSavingService">Salvataggio...</span>
              <span v-else>Salva Rettifica</span>
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Modal: Sblocca Prestazione (Solo Coordinamento) -->
    <div v-if="isUnlockServiceModalOpen" class="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4">
      <div class="bg-white rounded-2xl shadow-2xl max-w-lg w-full overflow-hidden animate-fade-in border border-slate-200">
        <div class="bg-gradient-to-r from-blue-600 to-indigo-700 px-6 py-4 text-white">
          <h3 class="text-base font-bold flex items-center gap-2">
            <span>🔓</span>
            <span>Revoca Cristallizzazione Prestazione</span>
          </h3>
          <p class="text-xs text-blue-100 mt-0.5">
            Intervento riservato alla Struttura di Coordinamento
          </p>
        </div>

        <div class="p-6 space-y-4">
          <p class="text-xs text-slate-700 leading-relaxed">
            Sei sicuro di voler <strong>sbloccare</strong> la prestazione erogata per il 
            <strong>{{ evaluation?.department?.name }}</strong>?
          </p>

          <div class="p-3 bg-blue-50 border border-blue-200 rounded-xl text-blue-900 text-xs">
            Sbloccando la prestazione, i referenti del dipartimento potranno nuovamente modificare la denominazione in Fase 1 e procedere a una nuova conferma.
          </div>

          <div class="flex items-center justify-end space-x-3 pt-3 border-t border-slate-100">
            <button
              @click="isUnlockServiceModalOpen = false"
              :disabled="unlockingService"
              class="px-4 py-2 text-xs font-bold text-slate-600 hover:bg-slate-100 rounded-lg transition-colors"
            >
              Annulla
            </button>
            <button
              @click="executeUnlockService"
              :disabled="unlockingService"
              class="px-5 py-2 text-xs font-extrabold text-white bg-blue-600 hover:bg-blue-700 rounded-lg transition-all shadow-md flex items-center space-x-1.5 cursor-pointer"
            >
              <span v-if="unlockingService">Sblocco in corso...</span>
              <span v-else>Conferma Sblocco</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Modal: Modifica Raccomandazioni Metodologiche (Solo Coordinamento) -->
    <div v-if="isEditGuidelinesModalOpen" class="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4">
      <div class="bg-white rounded-2xl shadow-2xl max-w-lg w-full overflow-hidden animate-fade-in border border-slate-200">
        <div class="bg-gradient-to-r from-italia-dark to-slate-900 px-6 py-4 text-white">
          <h3 class="text-base font-bold flex items-center gap-2">
            <span>📜</span>
            <span>Raccomandazioni Metodologiche del Coordinamento</span>
          </h3>
          <p class="text-xs text-slate-300 mt-0.5">
            Annualità {{ currentCampaign?.year || evaluation?.campaign_year }} • Visibile a tutti i referenti dipartimentali
          </p>
        </div>

        <form @submit.prevent="saveGuidelines" class="p-6 space-y-4">
          <div>
            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wider mb-1.5">
              Testo delle Raccomandazioni e Priorità Istituzionali
            </label>
            <textarea
              v-model="guidelinesDraft"
              rows="6"
              class="w-full text-xs rounded-lg border border-slate-300 p-3 focus:outline-none focus:ring-2 focus:ring-italia-blue text-slate-800"
              placeholder="Inserisci le indicazioni metodologiche, priorità di servizio o raccomandazioni operative rivolte ai referenti dipartimentali per questa annualità..."
            ></textarea>
            <p class="text-[10px] text-slate-500 mt-1">
              Questo testo comparirà in evidenza nella scheda di ciascuna delle strutture partecipanti.
            </p>
          </div>

          <div class="flex items-center justify-end space-x-3 pt-3 border-t border-slate-100">
            <button
              type="button"
              @click="isEditGuidelinesModalOpen = false"
              :disabled="savingGuidelines"
              class="px-4 py-2 text-xs font-bold text-slate-600 hover:bg-slate-100 rounded-lg transition-colors"
            >
              Annulla
            </button>
            <button
              type="submit"
              :disabled="savingGuidelines"
              class="px-5 py-2 text-xs font-extrabold text-white bg-italia-blue hover:bg-italia-dark rounded-lg transition-all shadow-md flex items-center space-x-1.5 cursor-pointer"
            >
              <span v-if="savingGuidelines">Salvataggio...</span>
              <span v-else>Salva Raccomandazioni</span>
            </button>
          </div>
        </form>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '../services/api'
import { useAuth } from '../stores/auth'
import { useBranding } from '../stores/branding'
import PhaseStepper from '../components/PhaseStepper.vue'
import CoordinationNotesModal from '../components/CoordinationNotesModal.vue'
import SupportReportModal from '../components/SupportReportModal.vue'

const route = useRoute()
const router = useRouter()
const { user, isCoordinator } = useAuth()
const { branding } = useBranding()

const isReportModalOpen = ref(false)

const campaigns = ref([])
const selectedCampaignId = ref(null)

const evaluation = ref(null)
const activeViewTab = ref('phases') // 'phases' | 'finalReport'
const currentPhaseNumber = ref(1)

const serviceName = ref('')
const serviceNameInputRef = ref(null)
const serviceDescription = ref('')
const serviceModified = ref(false)
const serviceSaving = ref(false)

const isConfirmServiceModalOpen = ref(false)
const confirmingService = ref(false)

const isCoordEditServiceModalOpen = ref(false)
const coordServiceName = ref('')
const coordServiceDescription = ref('')
const coordSavingService = ref(false)

const isUnlockServiceModalOpen = ref(false)
const unlockingService = ref(false)

const currentPhaseContent = ref('')
const currentPhaseStatus = ref('NON_AVVIATA')
const savingPhase = ref(false)
const saveSuccess = ref(false)
const departmentReferents = ref([])

// Attachments state
const showAttachments = ref(false) // Temporaneamente nascosto
const fileInput = ref(null)
const uploadingAttachment = ref(false)
const attachmentError = ref('')

// Autosave state
const autosaveStatus = ref(null) // null | 'pending' | 'saving' | 'saved'
const lastAutosavedAt = ref(null)
let autosaveTimer = null
let isProgrammaticChange = false

function getInitials(name) {
  if (!name) return branding.org_acronym || 'PA'
  const parts = name.replace(/Dott\.|Dott\.ssa|Ing\.|Arch\.|Geom\./gi, '').trim().split(' ')
  if (parts.length >= 2) return `${parts[0][0]}${parts[1][0]}`.toUpperCase()
  return name.slice(0, 2).toUpperCase()
}

const downloadingPdf = ref(false)
const submittingReport = ref(false)
const isSubmitModalOpen = ref(false)

const isReopenModalOpen = ref(false)
const reopenReason = ref('')

const isNotesModalOpen = ref(false)

const phaseGuidelines = {
  1: {
    title: "1. Scelta della prestazione erogata da sottomettere a valutazione partecipativa",
    guide: "Indica chiaramente quale servizio/prestazione il dipartimento ha deciso di sottoporre alla valutazione partecipativa. Specifica le motivazioni della scelta, la rilevanza per l'utenza esterna, i destinatari e l'ufficio responsabile."
  },
  2: {
    title: "2. Mapping degli stakeholders",
    guide: "Descrivi l'analisi e la mappatura dei portatori di interesse: chi sono i fruitori diretti, le associazioni di categoria, gli ordini professionali, i rappresentanti dei lavoratori o le realtà del terzo settore coinvolte nel processo."
  },
  3: {
    title: "3. Focus group con gli stakeholders",
    guide: "Riporta lo svolgimento dei tavoli di lavoro e degli incontri di focus group: date, soggetti partecipanti, sintesi dei temi trattati e soprattutto le criticità, le problematiche e i fabbisogni emersi dal confronto."
  },
  4: {
    title: "4. Implementazione dei miglioramenti delle criticità emersi dagli incontri",
    guide: "Descrivi le misure, le modifiche procedurali, organizzative o digitali che il dipartimento ha intrapreso o programmato per superare le criticità evidenziate nei focus group."
  },
  5: {
    title: "5. Customer satisfaction",
    guide: "Rendiconta la rilevazione della customer satisfaction: modalità e canali di somministrazione dei questionari, periodo di rilevazione, sintesi dei risultati di gradimento ottenuti e prospettive di miglioramento futuro."
  }
}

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

const isReadOnly = computed(() => {
  if (isSuspendedCampaign.value) return true
  if (isArchivedCampaign.value) return true
  if (evaluation.value?.is_submitted && !isCoordinator.value) return true
  return false
})

const isServiceConfirmed = computed(() => {
  return !!evaluation.value?.is_service_confirmed
})

const isServiceReadOnly = computed(() => {
  if (isReadOnly.value) return true
  if (isServiceConfirmed.value && !isCoordinator.value) return true
  return false
})

const activePhaseMeta = computed(() => {
  return phaseGuidelines[currentPhaseNumber.value] || phaseGuidelines[1]
})

const activePhase = computed(() => {
  if (!evaluation.value?.phases) return null
  return evaluation.value.phases.find(p => p.phase_number === currentPhaseNumber.value)
})

const currentPhaseAttachments = computed(() => {
  if (!evaluation.value?.attachments) return []
  return evaluation.value.attachments.filter(a => a.phase_number === currentPhaseNumber.value)
})

const campaignGuidelinesText = computed(() => {
  return evaluation.value?.campaign_notes_guidelines || currentCampaign.value?.notes_guidelines || ''
})

const isEditGuidelinesModalOpen = ref(false)
const guidelinesDraft = ref('')
const savingGuidelines = ref(false)

function openEditGuidelinesModal() {
  guidelinesDraft.value = campaignGuidelinesText.value
  isEditGuidelinesModalOpen.value = true
}

async function saveGuidelines() {
  const campId = evaluation.value?.campaign_id || currentCampaign.value?.id
  if (!campId) return
  savingGuidelines.value = true
  try {
    const updated = await api.updateCampaignGuidelines(campId, guidelinesDraft.value)
    if (evaluation.value) {
      evaluation.value.campaign_notes_guidelines = updated.notes_guidelines
    }
    if (currentCampaign.value) {
      currentCampaign.value.notes_guidelines = updated.notes_guidelines
    }
    const idx = campaigns.value.findIndex(c => c.id === campId)
    if (idx !== -1) {
      campaigns.value[idx].notes_guidelines = updated.notes_guidelines
    }
    isEditGuidelinesModalOpen.value = false
  } catch (err) {
    alert(`Errore durante il salvataggio delle raccomandazioni: ${err.message}`)
  } finally {
    savingGuidelines.value = false
  }
}

onMounted(async () => {
  await loadCampaigns()
  await loadEvaluation()
})

async function loadCampaigns() {
  try {
    const list = await api.getCampaigns()
    campaigns.value = list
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

async function loadEvaluation() {
  try {
    let evalId = route.params.id
    if (!evalId) {
      // Referent requesting own evaluation for selected campaign
      const list = await api.getEvaluations(selectedCampaignId.value)
      if (list && list.length > 0) {
        evalId = list[0].id
      } else {
        throw new Error('Nessuna scheda di valutazione disponibile per questa annualità')
      }
    }

    const data = await api.getEvaluationDetail(evalId)
    evaluation.value = data
    selectedCampaignId.value = data.campaign_id

    serviceName.value = data.service_name || ''
    serviceDescription.value = data.service_description || ''
    serviceModified.value = false

    syncActivePhase()

    // Fetch referents for this department
    if (data.department_id) {
      try {
        departmentReferents.value = await api.getUsers({ department_id: data.department_id, role: 'REFERENTE' })
      } catch (e) {
        console.error('Error fetching department referents', e)
      }
    }
  } catch (err) {
    alert(err.message)
    if (isCoordinator.value) {
      router.push('/dashboard')
    }
  }
}

async function onCampaignChange() {
  try {
    // If coordinator looking at specific department ID, find that department's evaluation in the chosen campaign
    let targetDeptId = evaluation.value?.department_id
    const evals = await api.getEvaluations(selectedCampaignId.value)
    
    let targetEval = null
    if (targetDeptId) {
      targetEval = evals.find(e => e.department_id === targetDeptId)
    } else if (evals.length > 0) {
      targetEval = evals[0]
    }

    if (targetEval) {
      if (route.params.id) {
        router.push(`/dipartimento/${targetEval.id}`)
      }
      const data = await api.getEvaluationDetail(targetEval.id)
      evaluation.value = data
      serviceName.value = data.service_name || ''
      serviceDescription.value = data.service_description || ''
      serviceModified.value = false
      syncActivePhase()
    } else {
      alert('Nessun dato per questo dipartimento nella campagna selezionata.')
    }
  } catch (err) {
    alert(err.message)
  }
}

function formatFileSize(bytes) {
  if (!bytes) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i]
}

function getFileIcon(filename) {
  if (!filename) return '📎'
  const ext = filename.split('.').pop().toLowerCase()
  if (ext === 'pdf') return '📄'
  if (['doc', 'docx', 'odt'].includes(ext)) return '📝'
  if (['xls', 'xlsx', 'ods', 'csv'].includes(ext)) return '📊'
  if (['png', 'jpg', 'jpeg'].includes(ext)) return '🖼️'
  if (ext === 'p7m') return '🔏'
  return '📎'
}

function triggerFileInput() {
  attachmentError.value = ''
  if (fileInput.value) {
    fileInput.value.click()
  }
}

async function handleFileUpload(event) {
  const file = event.target.files?.[0]
  if (!file) return

  // Max 15MB
  if (file.size > 15 * 1024 * 1024) {
    attachmentError.value = 'Il file selezionato supera la dimensione massima consentita di 15 MB.'
    event.target.value = ''
    return
  }

  uploadingAttachment.value = true
  attachmentError.value = ''
  try {
    const newAtt = await api.uploadPhaseAttachment(evaluation.value.id, currentPhaseNumber.value, file)
    if (!evaluation.value.attachments) {
      evaluation.value.attachments = []
    }
    evaluation.value.attachments.push(newAtt)
  } catch (err) {
    attachmentError.value = err.message || 'Errore durante il caricamento del documento.'
  } finally {
    uploadingAttachment.value = false
    event.target.value = ''
  }
}

async function handleDownloadAttachment(att) {
  try {
    await api.downloadAttachment(evaluation.value.id, att.id, att.original_filename)
  } catch (err) {
    alert(err.message || 'Errore durante il download del documento.')
  }
}

async function handleDeleteAttachment(att) {
  if (!confirm(`Sei sicuro di voler eliminare l'allegato "${att.original_filename}"? L'operazione non può essere annullata.`)) {
    return
  }
  try {
    await api.deleteAttachment(evaluation.value.id, att.id)
    if (evaluation.value.attachments) {
      evaluation.value.attachments = evaluation.value.attachments.filter(a => a.id !== att.id)
    }
  } catch (err) {
    alert(err.message || "Errore durante l'eliminazione dell'allegato.")
  }
}

// Autosave watcher & logic
watch(currentPhaseContent, (newVal) => {
  if (isProgrammaticChange || isReadOnly.value) return
  if (!activePhase.value) return
  if (newVal === (activePhase.value.content || '')) return

  autosaveStatus.value = 'pending'
  if (autosaveTimer) clearTimeout(autosaveTimer)
  autosaveTimer = setTimeout(async () => {
    await performAutosave()
  }, 3500)
})

async function performAutosave() {
  if (isReadOnly.value || !evaluation.value) return
  autosaveStatus.value = 'saving'
  try {
    const updated = await api.updatePhase(
      evaluation.value.id,
      currentPhaseNumber.value,
      currentPhaseContent.value,
      currentPhaseStatus.value
    )
    const pIdx = evaluation.value.phases.findIndex(p => p.phase_number === currentPhaseNumber.value)
    if (pIdx !== -1) {
      evaluation.value.phases[pIdx] = updated
    }
    autosaveStatus.value = 'saved'
    const now = new Date()
    lastAutosavedAt.value = now.toLocaleTimeString('it-IT', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
  } catch (err) {
    console.error('Autosave error:', err)
    autosaveStatus.value = null
  }
}

function syncActivePhase() {
  if (!evaluation.value?.phases) return
  if (autosaveTimer) clearTimeout(autosaveTimer)
  isProgrammaticChange = true
  autosaveStatus.value = null
  const p = evaluation.value.phases.find(item => item.phase_number === currentPhaseNumber.value)
  if (p) {
    currentPhaseContent.value = p.content || ''
    currentPhaseStatus.value = p.status || 'NON_AVVIATA'
  } else {
    currentPhaseContent.value = ''
    currentPhaseStatus.value = 'NON_AVVIATA'
  }
  setTimeout(() => {
    isProgrammaticChange = false
  }, 50)
}

function onSelectPhase(num) {
  if (autosaveTimer) clearTimeout(autosaveTimer)
  currentPhaseNumber.value = num
  syncActivePhase()
  saveSuccess.value = false
}

async function saveServiceName() {
  if (isServiceReadOnly.value) return
  serviceSaving.value = true
  try {
    const res = await api.updateServiceName(evaluation.value.id, serviceName.value, serviceDescription.value)
    evaluation.value.service_name = res.service_name
    evaluation.value.service_description = res.service_description
    evaluation.value.progress_percentage = res.progress_percentage
    evaluation.value.status = res.status
    serviceModified.value = false
  } catch (err) {
    alert(err.message)
  } finally {
    serviceSaving.value = false
  }
}

function openConfirmServiceModal() {
  if (!serviceName.value || !serviceName.value.trim()) {
    alert("Specificare la denominazione della prestazione erogata prima di procedere alla conferma.")
    serviceNameInputRef.value?.focus()
    return
  }
  isConfirmServiceModalOpen.value = true
}

async function executeConfirmService() {
  confirmingService.value = true
  try {
    const res = await api.confirmService(evaluation.value.id, serviceName.value, serviceDescription.value)
    evaluation.value.is_service_confirmed = true
    evaluation.value.service_name = res.service_name
    evaluation.value.service_description = res.service_description
    evaluation.value.service_confirmed_at = res.service_confirmed_at
    evaluation.value.service_confirmed_by_user_name = res.service_confirmed_by_user_name
    evaluation.value.progress_percentage = res.progress_percentage
    evaluation.value.status = res.status
    serviceModified.value = false
    isConfirmServiceModalOpen.value = false
    await loadEvaluation()
    alert("Prestazione erogata confermata e cristallizzata con successo! Su di essa si focalizzerà l'intero processo di Valutazione Partecipativa.")
  } catch (err) {
    alert(err.message || "Errore durante la conferma della prestazione")
  } finally {
    confirmingService.value = false
  }
}

function openCoordEditServiceModal() {
  coordServiceName.value = evaluation.value?.service_name || ''
  coordServiceDescription.value = evaluation.value?.service_description || ''
  isCoordEditServiceModalOpen.value = true
}

async function executeCoordEditService() {
  if (!coordServiceName.value.trim()) {
    alert("La denominazione della prestazione non può essere vuota.")
    return
  }
  coordSavingService.value = true
  try {
    const res = await api.updateServiceName(evaluation.value.id, coordServiceName.value, coordServiceDescription.value)
    evaluation.value.service_name = res.service_name
    evaluation.value.service_description = res.service_description
    serviceName.value = res.service_name
    serviceDescription.value = res.service_description
    serviceModified.value = false
    isCoordEditServiceModalOpen.value = false
    await loadEvaluation()
    alert("Prestazione erogata rettificata con successo dalla Struttura di Coordinamento.")
  } catch (err) {
    alert(err.message || "Errore durante la rettifica della prestazione")
  } finally {
    coordSavingService.value = false
  }
}

function openUnlockServiceModal() {
  isUnlockServiceModalOpen.value = true
}

async function executeUnlockService() {
  unlockingService.value = true
  try {
    await api.unlockService(evaluation.value.id)
    evaluation.value.is_service_confirmed = false
    evaluation.value.service_confirmed_at = null
    evaluation.value.service_confirmed_by_user_id = null
    evaluation.value.service_confirmed_by_user_name = null
    isUnlockServiceModalOpen.value = false
    await loadEvaluation()
    alert("Prestazione sbloccata con successo. I referenti del dipartimento possono ora modificarla e riconfermarla in Fase 1.")
  } catch (err) {
    alert(err.message || "Errore durante lo sblocco della prestazione")
  } finally {
    unlockingService.value = false
  }
}

async function saveCurrentPhase() {
  if (isReadOnly.value) return
  if (autosaveTimer) clearTimeout(autosaveTimer)
  autosaveStatus.value = null
  savingPhase.value = true
  saveSuccess.value = false
  try {
    const updated = await api.updatePhase(
      evaluation.value.id,
      currentPhaseNumber.value,
      currentPhaseContent.value,
      currentPhaseStatus.value
    )
    
    // Update local state
    const pIdx = evaluation.value.phases.findIndex(p => p.phase_number === currentPhaseNumber.value)
    if (pIdx !== -1) {
      evaluation.value.phases[pIdx] = updated
    }

    // Refresh full detail to get recomputed progress
    const fresh = await api.getEvaluationDetail(evaluation.value.id)
    evaluation.value = fresh

    saveSuccess.value = true
    setTimeout(() => {
      saveSuccess.value = false
    }, 4000)
  } catch (err) {
    alert(err.message)
  } finally {
    savingPhase.value = false
  }
}

async function handleDownloadPdf() {
  if (!evaluation.value) return
  downloadingPdf.value = true
  try {
    const code = evaluation.value.department?.code || 'STRUTTURA'
    const year = currentCampaign.value?.year || new Date().getFullYear()
    await api.downloadEvaluationPdf(evaluation.value.id, code, year)
  } catch (err) {
    alert(err.message)
  } finally {
    downloadingPdf.value = false
  }
}

function openSubmitConfirmation() {
  if (!serviceName.value.trim()) {
    alert("È necessario indicare la denominazione della prestazione erogata prima dell'invio.")
    return
  }
  isSubmitModalOpen.value = true
}

async function confirmSubmitEvaluation() {
  isSubmitModalOpen.value = false
  submittingReport.value = true
  try {
    await api.generateFinalReport(evaluation.value.id)
    const res = await api.submitEvaluation(evaluation.value.id)
    evaluation.value.status = res.status
    evaluation.value.is_submitted = true
    evaluation.value.submitted_at = res.submitted_at
    evaluation.value.progress_percentage = 100
    alert('Relazione Finale trasmessa con successo! La valutazione partecipativa annuale è formalmente chiusa.')
  } catch (err) {
    alert(err.message)
  } finally {
    submittingReport.value = false
  }
}

function openReopenModal() {
  reopenReason.value = ''
  isReopenModalOpen.value = true
}

async function confirmReopenEvaluation() {
  isReopenModalOpen.value = false
  try {
    const res = await api.reopenEvaluation(evaluation.value.id, reopenReason.value)
    evaluation.value.status = res.status
    evaluation.value.is_submitted = false
    evaluation.value.submitted_at = null
    evaluation.value.progress_percentage = res.progress_percentage
    alert('Pratica riaperta con successo per consentire al dipartimento di apportare le modifiche richieste.')
  } catch (err) {
    alert(err.message)
  }
}

function openNotes() {
  isNotesModalOpen.value = true
}

function onNoteAdded(newNote) {
  if (!evaluation.value.notes) evaluation.value.notes = []
  evaluation.value.notes.unshift(newNote)
}

function onNoteUpdated(updatedNote) {
  const idx = evaluation.value.notes.findIndex(n => n.id === updatedNote.id)
  if (idx !== -1) {
    evaluation.value.notes[idx] = updatedNote
  }
}

function getStatusLabel(status) {
  if (status === 'TRASMESSO') return 'Trasmessa'
  if (status === 'COMPLETATA') return 'Completata'
  if (status === 'IN_CORSO') return 'In corso'
  return 'Non avviata'
}

function getStatusBadgeClass(status) {
  if (status === 'TRASMESSO') return 'bg-emerald-600 text-white font-extrabold'
  if (status === 'COMPLETATA') return 'bg-emerald-100 text-emerald-800 border border-emerald-300'
  if (status === 'IN_CORSO') return 'bg-amber-100 text-amber-800 border border-amber-300'
  return 'bg-slate-100 text-slate-600 border border-slate-300'
}

function formatDate(isoString) {
  if (!isoString) return ''
  const d = new Date(isoString)
  return d.toLocaleDateString('it-IT', { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' })
}

function formatDateTime(isoString) {
  if (!isoString) return ''
  const d = new Date(isoString)
  return d.toLocaleDateString('it-IT', { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' })
}
</script>
