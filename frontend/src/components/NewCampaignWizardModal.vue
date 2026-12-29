<template>
  <div v-if="isOpen" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs">
    <div class="bg-white rounded-2xl shadow-2xl border border-slate-200 max-w-3xl w-full overflow-hidden animate-fade-in flex flex-col max-h-[92vh]">
      
      <!-- Wizard Institutional Header -->
      <div class="bg-gradient-to-r from-emerald-600 via-italia-blue to-italia-dark px-6 py-4 text-white shrink-0">
        <div class="flex items-center justify-between">
          <div class="flex items-center space-x-2.5">
            <span class="text-2xl">🏛️</span>
            <div>
              <div class="text-[11px] font-bold uppercase tracking-wider text-emerald-200">
                {{ branding.org_name }} • {{ branding.org_subtitle || 'Struttura di Coordinamento' }}
              </div>
              <h3 class="text-base font-black text-white leading-tight">
                Procedura Guidata — Configurazione e Avvio Nuova Annualità
              </h3>
            </div>
          </div>
          <button 
            @click="handleClose" 
            :disabled="actionLoading"
            class="text-white/80 hover:text-white p-1 rounded-lg hover:bg-white/10 transition-colors"
          >
            ✕
          </button>
        </div>

        <!-- Step Indicator Stepper -->
        <div class="grid grid-cols-4 gap-2 mt-4 pt-3 border-t border-white/20">
          <div 
            v-for="s in steps" 
            :key="s.num"
            @click="goToStep(s.num)"
            class="cursor-pointer text-left transition-all"
            :class="step === s.num ? 'opacity-100 font-bold' : (step > s.num ? 'opacity-80' : 'opacity-40')"
          >
            <div class="flex items-center space-x-1.5 text-[11px] mb-1">
              <span 
                class="w-5 h-5 rounded-full flex items-center justify-center text-[10px] font-black shrink-0"
                :class="step === s.num ? 'bg-white text-italia-dark shadow-sm' : (step > s.num ? 'bg-emerald-300 text-emerald-950 font-bold' : 'bg-white/20 text-white')"
              >
                {{ step > s.num ? '✓' : s.num }}
              </span>
              <span class="truncate hidden sm:inline">{{ s.title }}</span>
            </div>
            <div class="h-1 w-full rounded-full" :class="step >= s.num ? 'bg-white' : 'bg-white/20'"></div>
          </div>
        </div>
      </div>

      <!-- Wizard Scrollable Body -->
      <div class="p-6 overflow-y-auto flex-1 space-y-5 text-xs text-slate-700">
        
        <!-- Error Banner -->
        <div v-if="errorMsg" class="p-3 bg-red-50 border border-red-200 rounded-xl text-red-800 text-xs flex items-center justify-between">
          <div class="flex items-center space-x-2">
            <span>⚠️</span>
            <span class="font-bold">{{ errorMsg }}</span>
          </div>
          <button @click="errorMsg = ''" class="font-bold text-red-600 hover:text-red-900">✕</button>
        </div>

        <!-- ============================================== -->
        <!-- PASSO 1: Dati Istituzionali & Periodo Solare -->
        <!-- ============================================== -->
        <div v-if="step === 1" class="space-y-4">
          <div class="bg-slate-50 p-4 rounded-xl border border-slate-200">
            <h4 class="text-sm font-bold text-slate-900 flex items-center gap-2 mb-1">
              <span>📅</span>
              <span>Parametri Temporali e Vigenza Amministrativa</span>
            </h4>
            <p class="text-slate-500 text-[11px]">
              Le date sono precompilate sull'anno solare (1° Gennaio – 31 Dicembre), ma possono essere personalizzate liberamente dalla Struttura di Coordinamento.
            </p>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
            <!-- Year -->
            <div>
              <label class="block font-bold text-slate-700 uppercase mb-1">Anno di Riferimento *</label>
              <div class="relative">
                <input
                  :value="form.year"
                  type="number"
                  readonly
                  disabled
                  class="w-full text-base font-black px-3 py-2.5 rounded-lg border border-slate-300 bg-slate-100 text-slate-900 cursor-not-allowed select-none"
                />
                <div class="absolute inset-y-0 right-0 pr-3 flex items-center pointer-events-none text-emerald-700 text-[10px] font-bold">
                  🔒 Progressivo ({{ maxExistingYear }} + 1)
                </div>
              </div>
              <p class="text-[10px] text-slate-500 mt-1">L'anno è vincolato per continuità storica.</p>
            </div>

            <!-- Start Date -->
            <div>
              <label class="block font-bold text-slate-700 uppercase mb-1">Data Inizio Ciclo *</label>
              <input
                v-model="form.startDate"
                type="date"
                required
                class="w-full text-xs font-bold px-3 py-2.5 rounded-lg border border-slate-300 bg-white text-slate-900 focus:outline-none focus:ring-2 focus:ring-italia-blue"
              />
              <p class="text-[10px] text-slate-500 mt-1">Personalizzabile (predefinita: 01/01/{{ form.year }}).</p>
            </div>

            <!-- End Date -->
            <div>
              <label class="block font-bold text-slate-700 uppercase mb-1">Data Fine (Chiusura Auto) *</label>
              <input
                v-model="form.endDate"
                type="date"
                required
                :min="form.startDate || undefined"
                class="w-full text-xs font-bold px-3 py-2.5 rounded-lg border border-slate-300 bg-white text-slate-900 focus:outline-none focus:ring-2 focus:ring-italia-blue"
              />
              <p class="text-[10px] text-slate-500 mt-1">Chiusura automatica al termine indicato.</p>
            </div>
          </div>

          <!-- Title -->
          <div>
            <label class="block font-bold text-slate-700 uppercase mb-1">Titolo Istituzionale dell'Annualità *</label>
            <input
              v-model="form.title"
              type="text"
              required
              class="w-full text-xs font-bold px-3.5 py-2.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue text-slate-900"
              :placeholder="`Es. Valutazione Partecipativa ${form.year} - ${branding.org_name}`"
            />
          </div>

          <!-- Description / Strategic Guidance -->
          <div>
            <label class="block font-bold text-slate-700 uppercase mb-1">Linee di Indirizzo / Obiettivi Strategici del Ciclo</label>
            <textarea
              v-model="form.description"
              rows="3"
              class="w-full text-xs px-3.5 py-2 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue text-slate-800"
              placeholder="Obiettivi prioritari dell'annualità (es. transizione digitale, semplificazione procedimentale, ascolto dell'utenza e customer satisfaction)..."
            ></textarea>
          </div>

          <!-- Activation Mode Selector -->
          <div class="p-3.5 bg-emerald-50/70 border border-emerald-200 rounded-xl space-y-2">
            <label class="flex items-start space-x-3 cursor-pointer">
              <input
                type="checkbox"
                v-model="form.isActive"
                class="mt-1 h-4 w-4 text-emerald-600 focus:ring-emerald-500 border-slate-300 rounded"
              />
              <div>
                <span class="font-bold text-slate-900">Attiva immediatamente come Annualità in Corso</span>
                <p class="text-slate-600 text-[11px] mt-0.5 leading-relaxed">
                  L'annualità diventerà immediatamente operativa per tutti i referenti. In ottemperanza alla regola di unicità istituzionale, qualsiasi altro anno attualmente in corso verrà automaticamente archiviato in sola consultazione.
                </p>
              </div>
            </label>
          </div>
        </div>

        <!-- ============================================== -->
        <!-- PASSO 2: Perimetro Strutture Partecipanti -->
        <!-- ============================================== -->
        <div v-if="step === 2" class="space-y-4">
          <div class="bg-slate-50 p-4 rounded-xl border border-slate-200">
            <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <div>
                <h4 class="text-sm font-bold text-slate-900 flex items-center gap-2">
                  <span>🏛️</span>
                  <span>Perimetro delle Strutture Partecipanti</span>
                </h4>
                <p class="text-slate-500 text-[11px] mt-0.5">
                  Scegli quali dipartimenti, direzioni o uffici prenderanno parte alla Valutazione Partecipativa per l'annualità {{ form.year }}.
                </p>
              </div>
              <div class="text-right">
                <span class="px-2.5 py-1 rounded-full text-xs font-black bg-italia-blue text-white shadow-xs">
                  {{ selectedDepartmentIds.length }} selezionate su {{ allDepartments.length }}
                </span>
              </div>
            </div>

            <!-- Perimetro Modes -->
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-2.5 mt-3 pt-3 border-t border-slate-200">
              <button
                type="button"
                @click="applyPerimeterMode('inherit')"
                class="p-2.5 rounded-lg border text-left transition-all flex flex-col justify-between cursor-pointer"
                :class="perimeterMode === 'inherit' ? 'border-italia-blue bg-blue-50/80 text-italia-dark ring-2 ring-italia-blue/20' : 'border-slate-200 bg-white hover:bg-slate-50 text-slate-700'"
              >
                <div class="font-bold text-xs flex items-center gap-1.5">
                  <span>📥</span>
                  <span>Eredita da Anno Prec.</span>
                </div>
                <div class="text-[10px] text-slate-500 mt-1">
                  {{ previousCampaign ? `Replica il perimetro del ${previousCampaign.year} (${inheritedCount ?? '...'} str.)` : 'Usa l\'anagrafica censita' }}
                </div>
              </button>

              <button
                type="button"
                @click="applyPerimeterMode('all')"
                class="p-2.5 rounded-lg border text-left transition-all flex flex-col justify-between cursor-pointer"
                :class="perimeterMode === 'all' ? 'border-italia-blue bg-blue-50/80 text-italia-dark ring-2 ring-italia-blue/20' : 'border-slate-200 bg-white hover:bg-slate-50 text-slate-700'"
              >
                <div class="font-bold text-xs flex items-center gap-1.5">
                  <span>🌐</span>
                  <span>Tutte le Strutture</span>
                </div>
                <div class="text-[10px] text-slate-500 mt-1">Include l'intero organigramma censito ({{ allDepartments.length }})</div>
              </button>

              <button
                type="button"
                @click="applyPerimeterMode('custom')"
                class="p-2.5 rounded-lg border text-left transition-all flex flex-col justify-between cursor-pointer"
                :class="perimeterMode === 'custom' ? 'border-italia-blue bg-blue-50/80 text-italia-dark ring-2 ring-italia-blue/20' : 'border-slate-200 bg-white hover:bg-slate-50 text-slate-700'"
              >
                <div class="font-bold text-xs flex items-center gap-1.5">
                  <span>🎯</span>
                  <span>Personalizzata</span>
                </div>
                <div class="text-[10px] text-slate-500 mt-1">Selezione mirata con caselle di spunta</div>
              </button>
            </div>

            <!-- Inline CSV Import in Wizard Step 2 -->
            <div class="mt-3 pt-3 border-t border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-2 bg-emerald-50/70 p-2.5 rounded-lg border border-emerald-200">
              <div class="text-[11px] text-emerald-900">
                <strong>Importazione rapida da CSV:</strong> carica un file CSV (anche elenco a singola colonna) per aggiungere nuove strutture all'anagrafica e includerle automaticamente in questo ciclo.
              </div>
              <div class="flex items-center gap-2 shrink-0">
                <input
                  ref="wizardCsvInput"
                  type="file"
                  accept=".csv,text/csv"
                  class="hidden"
                  @change="handleWizardCsvImport"
                />
                <button
                  type="button"
                  @click="$refs.wizardCsvInput.click()"
                  :disabled="importingCsv"
                  class="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-[11px] font-bold transition-colors shadow-2xs cursor-pointer disabled:opacity-50"
                >
                  {{ importingCsv ? 'Importazione...' : '📄 Importa CSV Strutture' }}
                </button>
              </div>
            </div>
            <div v-if="csvImportMsg" class="mt-2 p-2.5 bg-emerald-50 border border-emerald-300 rounded-lg text-[11px] text-emerald-900 font-semibold">
              ✅ {{ csvImportMsg }}
            </div>
          </div>

          <!-- Quick search and bulk actions -->
          <div class="flex flex-col sm:flex-row items-center justify-between gap-3">
            <div class="relative w-full sm:w-72">
              <input
                v-model="deptSearch"
                type="text"
                placeholder="Filtra strutture per codice o nome..."
                class="w-full text-xs pl-8 pr-3 py-2 rounded-lg border border-slate-300 focus:outline-none focus:ring-1 focus:ring-italia-blue"
              />
              <span class="absolute left-2.5 top-2.5 text-slate-400">🔍</span>
            </div>

            <div class="flex items-center space-x-2 w-full sm:w-auto justify-end">
              <button
                type="button"
                @click="selectAllDepts"
                class="px-2.5 py-1 text-[11px] font-bold text-slate-700 bg-slate-100 hover:bg-slate-200 rounded-md transition-colors"
              >
                Seleziona Tutte
              </button>
              <button
                type="button"
                @click="deselectAllDepts"
                class="px-2.5 py-1 text-[11px] font-bold text-slate-700 bg-slate-100 hover:bg-slate-200 rounded-md transition-colors"
              >
                Deseleziona Tutte
              </button>
            </div>
          </div>

          <!-- Departments List Selection Table -->
          <div class="border border-slate-200 rounded-xl overflow-hidden max-h-72 overflow-y-auto">
            <table class="w-full text-left border-collapse text-xs">
              <thead class="bg-slate-50 text-[10px] font-bold text-slate-500 uppercase sticky top-0 border-b border-slate-200">
                <tr>
                  <th class="py-2.5 px-3 w-10 text-center">Includi</th>
                  <th class="py-2.5 px-3">Codice</th>
                  <th class="py-2.5 px-3">Denominazione Struttura</th>
                  <th class="py-2.5 px-3 text-center">Referenti Censiti</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-100">
                <tr 
                  v-for="dept in filteredDepartments" 
                  :key="dept.id"
                  @click="toggleDept(dept.id)"
                  class="hover:bg-slate-50 cursor-pointer transition-colors"
                  :class="selectedDepartmentIds.includes(dept.id) ? 'bg-blue-50/40' : ''"
                >
                  <td class="py-2 px-3 text-center" @click.stop>
                    <input
                      type="checkbox"
                      :value="dept.id"
                      v-model="selectedDepartmentIds"
                      class="h-4 w-4 text-italia-blue focus:ring-italia-blue border-slate-300 rounded cursor-pointer"
                    />
                  </td>
                  <td class="py-2 px-3 font-mono font-bold text-slate-700 whitespace-nowrap">
                    {{ dept.code }}
                  </td>
                  <td class="py-2 px-3">
                    <div class="font-bold text-slate-900">{{ dept.name }}</div>
                    <div v-if="dept.email" class="text-[10px] text-slate-500">{{ dept.email }}</div>
                  </td>
                  <td class="py-2 px-3 text-center">
                    <span 
                      class="px-2 py-0.5 rounded-full text-[10px] font-bold"
                      :class="(dept.referents_count || 0) > 0 ? 'bg-emerald-100 text-emerald-800' : 'bg-slate-100 text-slate-400'"
                    >
                      {{ dept.referents_count || 0 }} ref.
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- ============================================== -->
        <!-- PASSO 3: Metodologia e Monitoraggio delle 5 Fasi -->
        <!-- ============================================== -->
        <div v-if="step === 3" class="space-y-4">
          <div class="bg-slate-50 p-4 rounded-xl border border-slate-200">
            <h4 class="text-sm font-bold text-slate-900 flex items-center gap-2 mb-1">
              <span>📐</span>
              <span>Modello Metodologico e Ciclo delle 5 Fasi</span>
            </h4>
            <p class="text-slate-500 text-[11px]">
              Il modello di Valutazione Partecipativa struttura il percorso istruttorio in 5 tappe progressive.
            </p>
          </div>

          <!-- Visual summary of the 5 phases -->
          <div class="grid grid-cols-1 md:grid-cols-5 gap-2.5">
            <div class="p-3 bg-white border border-slate-200 rounded-xl space-y-1 shadow-2xs">
              <div class="text-[10px] font-black uppercase text-italia-blue">Fase 1</div>
              <div class="font-bold text-slate-900 text-xs">Prestazione & Stakeholder</div>
              <div class="text-[10px] text-slate-500">Scelta servizio e cristallizzazione formale del target</div>
            </div>

            <div class="p-3 bg-white border border-slate-200 rounded-xl space-y-1 shadow-2xs">
              <div class="text-[10px] font-black uppercase text-italia-blue">Fase 2</div>
              <div class="font-bold text-slate-900 text-xs">Coinvolgimento & Panel</div>
              <div class="text-[10px] text-slate-500">Mappatura cittadini, utenti, imprese e associazioni</div>
            </div>

            <div class="p-3 bg-white border border-slate-200 rounded-xl space-y-1 shadow-2xs">
              <div class="text-[10px] font-black uppercase text-italia-blue">Fase 3</div>
              <div class="font-bold text-slate-900 text-xs">Rilevazione & Ascolto</div>
              <div class="text-[10px] text-slate-500">Questionari, focus group e customer satisfaction</div>
            </div>

            <div class="p-3 bg-white border border-slate-200 rounded-xl space-y-1 shadow-2xs">
              <div class="text-[10px] font-black uppercase text-italia-blue">Fase 4</div>
              <div class="font-bold text-slate-900 text-xs">Piano di Miglioramento</div>
              <div class="text-[10px] text-slate-500">Analisi criticità e impegni operativi della struttura</div>
            </div>

            <div class="p-3 bg-white border border-slate-200 rounded-xl space-y-1 shadow-2xs">
              <div class="text-[10px] font-black uppercase text-italia-blue">Fase 5</div>
              <div class="font-bold text-slate-900 text-xs">Relazione & Restituzione</div>
              <div class="text-[10px] text-slate-500">Report finale unico in PDF e sintesi consolidata</div>
            </div>
          </div>

          <!-- Methodological Guidance Notes -->
          <div class="space-y-1.5">
            <label class="block font-bold text-slate-700 uppercase">Raccomandazioni Metodologiche del Coordinamento per l'Anno {{ form.year }}</label>
            <textarea
              v-model="form.notesGuidelines"
              rows="3"
              class="w-full text-xs px-3.5 py-2 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-italia-blue text-slate-800"
              placeholder="Inserisci eventuali indicazioni metodologiche, priorità di servizio o raccomandazioni operative rivolte ai referenti dipartimentali per questa annualità..."
            ></textarea>
            <p class="text-[10px] text-slate-500">Queste note rimarranno annotate come indirizzo istruttorio del ciclo.</p>
          </div>

          <!-- Procedural Safeguards Box -->
          <div class="p-3.5 bg-blue-50/70 border border-blue-200 rounded-xl text-blue-900 text-xs space-y-1">
            <div class="font-bold flex items-center gap-1.5">
              <span>🔒</span>
              <span>Regola di Cristallizzazione della Prestazione in Fase 1</span>
            </div>
            <p class="text-[11px] text-blue-800 leading-relaxed">
              In Fase 1, ciascun referente dovrà confermare la prestazione erogata tramite il tasto dedicato. 
              Una volta cristallizzata, la prestazione non potrà più essere alterata dal dipartimento, garantendo solidità e coerenza a tutto l'iter di valutazione. Eventuali sblocchi rimarranno ad esclusivo appannaggio del Coordinamento.
            </p>
          </div>
        </div>

        <!-- ============================================== -->
        <!-- PASSO 4: Quadro di Sintesi e Conferma Avvio -->
        <!-- ============================================== -->
        <div v-if="step === 4" class="space-y-4">
          <div class="bg-gradient-to-r from-emerald-50 to-teal-50 p-4 rounded-xl border border-emerald-300">
            <h4 class="text-sm font-black text-emerald-900 flex items-center gap-2 mb-1">
              <span>📋</span>
              <span>Quadro di Sintesi — Annualità {{ form.year }}</span>
            </h4>
            <p class="text-emerald-800 text-[11px]">
              Verifica tutti i dettagli prima di confermare la creazione e inizializzazione del nuovo ciclo solare.
            </p>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <!-- Box Dati Annualità -->
            <div class="bg-white p-4 rounded-xl border border-slate-200 space-y-2.5">
              <div class="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Riferimenti Istituzionali</div>
              <div>
                <div class="text-xs text-slate-500">Denominazione Ciclo:</div>
                <div class="font-bold text-slate-900 text-sm">{{ form.title }}</div>
              </div>
              <div class="grid grid-cols-2 gap-2 text-xs">
                <div>
                  <div class="text-slate-500 text-[10px]">Periodo di Vigenza:</div>
                  <div class="font-bold text-slate-800">{{ formatDateIt(form.startDate) }} – {{ formatDateIt(form.endDate) }}</div>
                </div>
                <div>
                  <div class="text-slate-500 text-[10px]">Stato Iniziale:</div>
                  <span 
                    class="font-black text-[10px] px-2 py-0.5 rounded-full inline-block mt-0.5"
                    :class="form.isActive ? 'bg-emerald-100 text-emerald-800' : 'bg-slate-100 text-slate-700'"
                  >
                    {{ form.isActive ? 'APERTA / IN CORSO' : 'PROGRAMMATA' }}
                  </span>
                </div>
              </div>
            </div>

            <!-- Box Perimetro -->
            <div class="bg-white p-4 rounded-xl border border-slate-200 space-y-2.5">
              <div class="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Perimetro Partecipanti</div>
              <div class="flex items-center space-x-3">
                <div class="text-3xl font-black text-italia-blue">{{ selectedDepartmentIds.length }}</div>
                <div class="text-xs text-slate-600">
                  Strutture incluse nel ciclo {{ form.year }}.<br/>
                  <span class="text-slate-400 text-[10px]">Verranno generate {{ selectedDepartmentIds.length }} schede di valutazione e {{ selectedDepartmentIds.length * 5 }} fasi procedimentali.</span>
                </div>
              </div>
              <div class="text-[10px] text-slate-500 flex flex-wrap gap-1 max-h-20 overflow-y-auto pt-1">
                <span 
                  v-for="dept in selectedDepartmentsSummary" 
                  :key="dept.id"
                  class="px-1.5 py-0.5 bg-slate-100 text-slate-700 rounded border border-slate-200 font-mono text-[9px]"
                >
                  {{ dept.code }}
                </span>
              </div>
            </div>
          </div>

          <!-- Legal & Procedural Reminders -->
          <div class="p-3.5 bg-slate-50 border border-slate-200 rounded-xl space-y-1.5 text-[11px] text-slate-600">
            <div class="font-bold text-slate-800 flex items-center gap-1.5">
              <span>⚖️</span>
              <span>Regole Istituzionali Applicate:</span>
            </div>
            <div>• <strong>Unicità dell'anno in corso:</strong> Aprendo il {{ form.year }}, l'annualità attualmente attiva verrà contestualmente archiviata.</div>
            <div>• <strong>Chiusura automatica:</strong> Oltre il {{ formatDateIt(form.endDate) }} la valutazione si chiuderà d'ufficio e transiterà in sola consultazione (le date restano comunque modificabili dal Coordinamento).</div>
            <div>• <strong>Integrità amministrativa:</strong> Non è consentita la cancellazione di annualità; sarà possibile porre l'annualità in sospensione temporanea.</div>
          </div>
        </div>

      </div>

      <!-- Wizard Navigation Footer -->
      <div class="bg-slate-50 px-6 py-4 border-t border-slate-200 flex items-center justify-between shrink-0">
        <div>
          <button
            v-if="step > 1"
            type="button"
            @click="prevStep"
            :disabled="actionLoading"
            class="px-4 py-2 text-xs font-bold text-slate-700 hover:bg-slate-200 rounded-lg transition-colors flex items-center space-x-1"
          >
            <span>← Indietro</span>
          </button>
        </div>

        <div class="flex items-center space-x-3">
          <button
            type="button"
            @click="handleClose"
            :disabled="actionLoading"
            class="px-4 py-2 text-xs font-bold text-slate-600 hover:bg-slate-200 rounded-lg transition-colors"
          >
            Annulla
          </button>

          <button
            v-if="step < 4"
            type="button"
            @click="nextStep"
            :disabled="actionLoading || (step === 2 && selectedDepartmentIds.length === 0)"
            class="px-5 py-2 text-xs font-bold text-white bg-italia-blue hover:bg-italia-dark rounded-lg shadow-md transition-all flex items-center space-x-1.5 disabled:opacity-50"
          >
            <span>Avanti →</span>
          </button>

          <button
            v-if="step === 4"
            type="button"
            @click="submitWizard"
            :disabled="actionLoading"
            class="px-6 py-2.5 text-xs font-black text-white bg-emerald-600 hover:bg-emerald-700 rounded-lg shadow-md hover:shadow-lg transition-all flex items-center space-x-2 disabled:opacity-50"
          >
            <span v-if="actionLoading">Inizializzazione in corso...</span>
            <span v-else>🚀 Conferma e Avvia Annualità {{ form.year }}</span>
          </button>
        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { api } from '../services/api'
import { useBranding } from '../stores/branding'

const { branding } = useBranding()

const props = defineProps({
  isOpen: {
    type: Boolean,
    default: false
  },
  maxExistingYear: {
    type: Number,
    required: true
  },
  campaigns: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['close', 'campaign-created'])

const step = ref(1)
const actionLoading = ref(false)
const errorMsg = ref('')

const steps = [
  { num: 1, title: '1. Dati & Vigenza' },
  { num: 2, title: '2. Perimetro' },
  { num: 3, title: '3. Metodologia' },
  { num: 4, title: '4. Riepilogo & Avvio' }
]

const form = ref({
  year: 2027,
  title: '',
  description: '',
  startDate: '',
  endDate: '',
  isActive: true,
  notesGuidelines: ''
})

function formatDateIt(isoStr) {
  if (!isoStr) return ''
  const parts = isoStr.split('-')
  if (parts.length === 3) return `${parts[2]}/${parts[1]}/${parts[0]}`
  return isoStr
}

const allDepartments = ref([])
const selectedDepartmentIds = ref([])
const perimeterMode = ref('inherit')
const deptSearch = ref('')
const inheritedCount = ref(null)
const importingCsv = ref(false)
const csvImportMsg = ref('')
const wizardCsvInput = ref(null)

const previousCampaign = computed(() => {
  const prev = (props.campaigns || [])
    .filter(c => c.year < form.value.year)
    .sort((a, b) => b.year - a.year)
  return prev.length > 0 ? prev[0] : null
})

// Initialize form values when wizard is opened
watch(() => props.isOpen, async (opened) => {
  if (opened) {
    step.value = 1
    errorMsg.value = ''
    csvImportMsg.value = ''
    inheritedCount.value = null
    const yr = props.maxExistingYear + 1
    form.value = {
      year: yr,
      title: `Valutazione Partecipativa ${yr} - ${branding.org_name}`,
      description: '',
      startDate: `${yr}-01-01`,
      endDate: `${yr}-12-31`,
      isActive: true,
      notesGuidelines: ''
    }
    await loadDepartments()
    await applyPerimeterMode('inherit')
  }
})

async function loadDepartments() {
  try {
    const data = await api.getDepartments()
    allDepartments.value = data || []
  } catch (err) {
    errorMsg.value = err.message || 'Errore durante il caricamento delle strutture'
  }
}

async function applyPerimeterMode(mode) {
  perimeterMode.value = mode
  if (mode === 'all') {
    selectedDepartmentIds.value = allDepartments.value.map(d => d.id)
  } else if (mode === 'inherit') {
    if (previousCampaign.value) {
      try {
        const res = await api.getCampaignDepartments(previousCampaign.value.id)
        const partIds = (res.participating || []).map(p => p.department_id)
        inheritedCount.value = partIds.length
        selectedDepartmentIds.value = partIds.length > 0
          ? partIds
          : allDepartments.value.map(d => d.id)
      } catch (err) {
        selectedDepartmentIds.value = allDepartments.value.map(d => d.id)
      }
    } else {
      selectedDepartmentIds.value = allDepartments.value.map(d => d.id)
    }
  }
}

async function handleWizardCsvImport(event) {
  const file = event.target.files?.[0]
  if (!file) return
  importingCsv.value = true
  errorMsg.value = ''
  csvImportMsg.value = ''
  try {
    const res = await api.importDepartmentsCsv(file, null)
    await loadDepartments()
    const importedCodes = new Set(
      (res.details || [])
        .filter(d => d.status !== 'ERRORE')
        .map(d => d.code)
    )
    const currentSet = new Set(selectedDepartmentIds.value)
    for (const dept of allDepartments.value) {
      if (importedCodes.has(dept.code)) {
        currentSet.add(dept.id)
      }
    }
    selectedDepartmentIds.value = Array.from(currentSet)
    perimeterMode.value = 'custom'
    csvImportMsg.value = `CSV elaborato: ${res.created_count} nuove create, ${res.updated_count} aggiornate. Tutte le strutture importate sono ora selezionate nel perimetro (${selectedDepartmentIds.value.length} totali).`
  } catch (err) {
    errorMsg.value = err.message || 'Errore durante l\'importazione del file CSV'
  } finally {
    importingCsv.value = false
    if (event.target) event.target.value = ''
  }
}

function selectAllDepts() {
  perimeterMode.value = 'custom'
  selectedDepartmentIds.value = allDepartments.value.map(d => d.id)
}

function deselectAllDepts() {
  perimeterMode.value = 'custom'
  selectedDepartmentIds.value = []
}

function toggleDept(deptId) {
  perimeterMode.value = 'custom'
  const idx = selectedDepartmentIds.value.indexOf(deptId)
  if (idx === -1) {
    selectedDepartmentIds.value.push(deptId)
  } else {
    selectedDepartmentIds.value.splice(idx, 1)
  }
}

const filteredDepartments = computed(() => {
  if (!deptSearch.value) return allDepartments.value
  const q = deptSearch.value.toLowerCase().trim()
  return allDepartments.value.filter(d => 
    d.code.toLowerCase().includes(q) || 
    d.name.toLowerCase().includes(q) ||
    (d.email && d.email.toLowerCase().includes(q))
  )
})

const selectedDepartmentsSummary = computed(() => {
  return allDepartments.value.filter(d => selectedDepartmentIds.value.includes(d.id))
})

function nextStep() {
  errorMsg.value = ''
  if (step.value === 1) {
    if (!form.value.title.trim()) {
      errorMsg.value = 'Il titolo istituzionale è obbligatorio'
      return
    }
    if (!form.value.startDate || !form.value.endDate) {
      errorMsg.value = 'Le date di inizio e fine ciclo sono obbligatorie'
      return
    }
    if (form.value.startDate > form.value.endDate) {
      errorMsg.value = 'La data di inizio non può essere successiva alla data di fine'
      return
    }
  }
  if (step.value === 2) {
    if (allDepartments.value.length > 0 && selectedDepartmentIds.value.length === 0) {
      errorMsg.value = 'Seleziona almeno una struttura per il perimetro di valutazione'
      return
    }
  }
  if (step.value < 4) {
    step.value++
  }
}

function prevStep() {
  errorMsg.value = ''
  if (step.value > 1) {
    step.value--
  }
}

function goToStep(num) {
  if (num < step.value) {
    step.value = num
  } else if (num === step.value + 1) {
    nextStep()
  }
}

function handleClose() {
  emit('close')
}

async function submitWizard() {
  actionLoading.value = true
  errorMsg.value = ''
  try {
    const yr = form.value.year
    const startDate = form.value.startDate || `${yr}-01-01`
    const endDate = form.value.endDate || `${yr}-12-31`
    const payload = {
      year: yr,
      title: form.value.title.trim(),
      description: form.value.description.trim() || `Ciclo annuale di valutazione partecipativa dal ${formatDateIt(startDate)} al ${formatDateIt(endDate)}`,
      start_date: startDate,
      end_date: endDate,
      is_active: form.value.isActive,
      department_ids: Array.from(new Set(selectedDepartmentIds.value)),
      inherit_departments: perimeterMode.value === 'inherit',
      notes_guidelines: form.value.notesGuidelines ? form.value.notesGuidelines.trim() : null
    }

    const res = await api.createCampaign(payload)
    emit('campaign-created', res)
    emit('close')
  } catch (err) {
    errorMsg.value = err.message || 'Errore durante la creazione della nuova annualità'
  } finally {
    actionLoading.value = false
  }
}

onMounted(async () => {
  if (props.isOpen) {
    await loadDepartments()
  }
})
</script>
