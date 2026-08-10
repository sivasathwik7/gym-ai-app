// ====================================================
// FITFORGE AI SYSTEM — FULL FRONTEND ENGINE
// ====================================================

const API_BASE = '';
let authToken = localStorage.getItem('fitpulse_token') || '';
let userProfile = null;
let masterExercises = [];
let masterFoods = [];
let activeSessionExercises = [];
let todayWaterVolumeMl = 0;
let todayLoggedMeals = [];
let selectedFoodForLog = null;
let activeMuscleFilter = 'all';

// Rest Timer Global State
let restTimerInterval = null;
let restTimerSecondsLeft = 0;
let isRestTimerPaused = false;

// Initialize on DOM Ready
document.addEventListener('DOMContentLoaded', () => {
  setTopbarDate();
  if (authToken) {
    bootApp();
  } else {
    showAuthScreen();
  }
});

function setTopbarDate() {
  const options = { weekday: 'long', month: 'short', day: 'numeric', year: 'numeric' };
  const dateStr = new Date().toLocaleDateString('en-US', options);
  const el = document.getElementById('topbar-date');
  if (el) el.textContent = dateStr;
}

function showAuthScreen() {
  document.getElementById('auth-screen').style.display = 'block';
  document.getElementById('app-screen').style.display = 'none';
}

async function bootApp() {
  document.getElementById('auth-screen').style.display = 'none';
  document.getElementById('app-screen').style.display = 'block';
  await refreshProfile();
  await loadExercisesLibrary();
  await loadFoodsDatabase();
  await loadDashboardView();
}

// ----------------------------------------------------
// AUTHENTICATION HANDLERS
// ----------------------------------------------------
function showAuthMode(mode) {
  document.getElementById('form-login').style.display = mode === 'login' ? 'block' : 'none';
  document.getElementById('form-register').style.display = mode === 'register' ? 'block' : 'none';
  document.getElementById('tab-btn-login').classList.toggle('active', mode === 'login');
  document.getElementById('tab-btn-register').classList.toggle('active', mode === 'register');
}

async function handleLoginSubmit(e) {
  e.preventDefault();
  const email = document.getElementById('login-email').value.trim();
  const password = document.getElementById('login-password').value;
  const errorEl = document.getElementById('login-error-msg');
  errorEl.textContent = '';

  try {
    const res = await requestAPI('/api/auth/login', 'POST', { email, password }, false);
    authToken = res.access_token;
    localStorage.setItem('fitpulse_token', authToken);
    await bootApp();
  } catch (err) {
    errorEl.textContent = 'Invalid credentials. Check email & password.';
  }
}

async function handleRegisterSubmit(e) {
  e.preventDefault();
  const email = document.getElementById('reg-email').value.trim();
  const password = document.getElementById('reg-password').value;
  const errorEl = document.getElementById('reg-error-msg');
  errorEl.textContent = '';

  if (password.length < 8) {
    errorEl.textContent = 'Password must be at least 8 characters long.';
    return;
  }

  try {
    const res = await requestAPI('/api/auth/register', 'POST', { email, password }, false);
    authToken = res.access_token;
    localStorage.setItem('fitpulse_token', authToken);
    await bootApp();
  } catch (err) {
    errorEl.textContent = 'Registration failed. Email may already be registered.';
  }
}

function executeLogout() {
  authToken = '';
  localStorage.removeItem('fitpulse_token');
  showAuthScreen();
}

// ----------------------------------------------------
// USER PROFILE MANAGEMENT
// ----------------------------------------------------
async function refreshProfile() {
  try {
    userProfile = await requestAPI('/api/auth/profile', 'GET');
    renderProfileState();
  } catch (err) {
    console.error('Failed to load user profile:', err);
  }
}

function renderProfileState() {
  if (!userProfile) return;
  const name = userProfile.name || 'Athlete';
  const goalStr = userProfile.goal ? userProfile.goal.replace(/_/g, ' ') : 'General Fitness';

  document.getElementById('topbar-greeting').textContent = `Welcome Back, ${name} ⚡`;
  document.getElementById('sidebar-user-name').textContent = name;
  document.getElementById('sidebar-user-status').textContent = `${goalStr.toUpperCase()}`;
  document.getElementById('sidebar-avatar').textContent = name.charAt(0).toUpperCase();

  const calTarget = userProfile.calorie_target ? Math.round(userProfile.calorie_target) : 2500;
  const protTarget = userProfile.protein_target_g ? Math.round(userProfile.protein_target_g) : 175;

  document.getElementById('dash-cal-target').textContent = `Target: ${calTarget.toLocaleString()} kcal`;
  document.getElementById('dash-prot-target').textContent = `Target: ${protTarget} g`;
  document.getElementById('macro-hero-cal-target').textContent = `Target: ${calTarget.toLocaleString()} kcal`;
  document.getElementById('macro-hero-prot-target').textContent = `Target: ${protTarget} g`;
}

// ----------------------------------------------------
// NAVIGATION SYSTEM
// ----------------------------------------------------
function navigate(tabId) {
  const tabs = ['dashboard', 'workouts', 'nutrition', 'progress', 'calendar', 'trainer', 'aichat', 'reports'];
  tabs.forEach(t => {
    const pageEl = document.getElementById(`tab-${t}`);
    const navEl = document.getElementById(`nav-${t}`);
    if (pageEl) pageEl.style.display = 'none';
    if (navEl) navEl.classList.remove('active');
  });

  const activePage = document.getElementById(`tab-${tabId}`);
  const activeNav = document.getElementById(`nav-${tabId}`);
  if (activePage) activePage.style.display = 'block';
  if (activeNav) activeNav.classList.add('active');

  if (tabId === 'dashboard') loadDashboardView();
  if (tabId === 'workouts') renderWorkoutHistoryTable();
  if (tabId === 'nutrition') loadNutritionTabState();
  if (tabId === 'progress') loadProgressTabState();
  if (tabId === 'calendar') loadCalendarView();
  if (tabId === 'trainer') loadTrainerAnalyticsTab();
  if (tabId === 'reports') loadReportsView();

  // Scroll main content to top on navigation
  const mainEl = document.querySelector('.app-main');
  if (mainEl) mainEl.scrollTop = 0;
}

// Sub-tab switchers
function switchNutriTab(tab) {
  document.getElementById('nutri-tab-today').style.display = tab === 'today' ? 'block' : 'none';
  document.getElementById('nutri-tab-sleep').style.display = tab === 'sleep' ? 'block' : 'none';
  document.getElementById('nutri-tab-btn-today').classList.toggle('active', tab === 'today');
  document.getElementById('nutri-tab-btn-sleep').classList.toggle('active', tab === 'sleep');
}

function switchReportTab(tab) {
  document.getElementById('report-tab-weekly').style.display = tab === 'weekly' ? 'block' : 'none';
  document.getElementById('report-tab-monthly').style.display = tab === 'monthly' ? 'block' : 'none';
  document.getElementById('report-tab-btn-weekly').classList.toggle('active', tab === 'weekly');
  document.getElementById('report-tab-btn-monthly').classList.toggle('active', tab === 'monthly');
}

// ----------------------------------------------------
// TAB 1: DASHBOARD
// ----------------------------------------------------
async function loadDashboardView() {
  try {
    const summary = await requestAPI('/api/trainer/summary', 'GET');
    const msgs = summary.coach_messages || [];
    const container = document.getElementById('dash-ai-messages');
    if (msgs.length > 0) {
      container.innerHTML = msgs.map(m => `<div class="ai-msg-bullet">• ${m}</div>`).join('');
    } else {
      container.innerHTML = `<div class="ai-msg-bullet">• Keep logging workouts & meals for real-time coach feedback.</div>`;
    }
  } catch (err) {}

  try {
    const weekly = await requestAPI('/api/trainer/weekly', 'GET');
    const count = weekly.workouts_completed || 0;
    document.getElementById('dash-streak-val').innerHTML = `7 <span class="unit">Days</span>`;
    document.getElementById('dash-sessions-count').textContent = `${count} Sessions Completed This Week`;
  } catch (err) {}

  try {
    const workouts = await requestAPI('/api/workouts', 'GET');
    renderRecentWorkoutsList(workouts);
  } catch (err) {}

  try {
    const prs = await requestAPI('/api/workouts/prs', 'GET');
    renderPRsWall(prs);
  } catch (err) {}

  await loadNutritionTabState();
}

function renderRecentWorkoutsList(workouts) {
  const el = document.getElementById('dash-recent-workouts');
  if (!el) return;
  if (!workouts || workouts.length === 0) {
    el.innerHTML = `<div class="empty-state-box">No workout sessions logged yet. Click "+ Session" to begin!</div>`;
    return;
  }

  el.innerHTML = workouts.slice(0, 4).map(w => {
    const count = w.exercises ? w.exercises.length : 0;
    const dateStr = formatDate(w.started_at);
    return `
      <div class="ex-item-card">
        <div>
          <div style="font-weight:700">🏋️ ${w.name}</div>
          <div class="food-meta">${count} exercises &nbsp;|&nbsp; ${dateStr}</div>
        </div>
        <span class="badge-cyan">${w.status.toUpperCase()}</span>
      </div>
    `;
  }).join('');
}

function renderPRsWall(prs) {
  const el = document.getElementById('dash-prs-wall');
  if (!el) return;
  if (!prs || prs.length === 0) {
    el.innerHTML = `<div class="empty-state-box" style="grid-column: 1 / -1;">Log heavy workout sets to trigger auto-calculated Personal Records! 🏆</div>`;
    return;
  }

  const seen = new Set();
  el.innerHTML = prs.slice(0, 6).map(pr => {
    const exName = pr.exercise ? pr.exercise.name : 'Exercise';
    const key = `${exName}-${pr.category}`;
    if (seen.has(key)) return '';
    seen.add(key);

    const unit = pr.category.includes('reps') ? ' reps' : ' kg';
    return `
      <div class="pr-card-badge">
        <div>
          <div class="pr-ex-name">${exName}</div>
          <div class="pr-category">${pr.category.replace(/_/g, ' ')}</div>
        </div>
        <div class="pr-value">${pr.value}${unit}</div>
      </div>
    `;
  }).join('');
}

// ----------------------------------------------------
// TAB 2: WORKOUT STUDIO & IN-WORKOUT REST TIMER
// ----------------------------------------------------
async function loadExercisesLibrary() {
  try {
    masterExercises = await requestAPI('/api/workouts/exercises', 'GET', null, false);
    renderExerciseLibrary();
  } catch (err) {}
}

function renderExerciseLibrary() {
  const container = document.getElementById('exercise-library-list');
  if (!container) return;

  const query = (document.getElementById('ex-search-input')?.value || '').toLowerCase();
  
  let list = masterExercises;
  if (activeMuscleFilter !== 'all') {
    list = list.filter(e => e.category.toLowerCase() === activeMuscleFilter.toLowerCase());
  }
  if (query) {
    list = list.filter(e => e.name.toLowerCase().includes(query) || e.category.toLowerCase().includes(query));
  }

  if (list.length === 0) {
    container.innerHTML = `<div class="empty-state-box">No exercises matching criteria.</div>`;
    return;
  }

  container.innerHTML = list.map(ex => `
    <div class="ex-item-card">
      <div>
        <div style="font-weight:700;font-size:.9rem">${ex.name}</div>
        <div class="food-meta">${ex.difficulty} <span class="badge-tag">${ex.category.toUpperCase()}</span></div>
      </div>
      <button class="btn btn-outline btn-sm" onclick="addExerciseToActiveSession(${ex.id}, '${ex.name.replace(/'/g, "\\'")}', '${ex.category}')">+ Add</button>
    </div>
  `).join('');
}

function handleExerciseSearch() { renderExerciseLibrary(); }

function filterMuscleCategory(category) {
  activeMuscleFilter = category;
  const pills = document.querySelectorAll('#muscle-category-pills .pill');
  pills.forEach(p => p.classList.remove('active'));
  event.target.classList.add('active');
  renderExerciseLibrary();
}

function addExerciseToActiveSession(id, name, category) {
  activeSessionExercises.push({
    exercise_id: id,
    name,
    category,
    sets: [createDefaultSet(1), createDefaultSet(2), createDefaultSet(3)]
  });
  renderActiveWorkoutBuilder();
  triggerToast(`Added ${name} to session`);
}

function createDefaultSet(setNum) {
  return { set_number: setNum, weight_kg: 60.0, reps: 10, is_completed: false };
}

function renderActiveWorkoutBuilder() {
  const container = document.getElementById('active-workout-builder');
  if (!container) return;

  if (activeSessionExercises.length === 0) {
    container.innerHTML = `
      <div class="empty-workout-notice">
        <div class="notice-icon">🏋️</div>
        <h4>Your Session is Empty</h4>
        <p>Click "+ Add" on exercises from the library on the left to build your workout.</p>
      </div>
    `;
    return;
  }

  container.innerHTML = activeSessionExercises.map((we, ei) => `
    <div class="builder-ex-card">
      <div class="builder-ex-header">
        <div>
          <span style="font-weight:800;font-size:1rem">${we.name}</span>
          <span class="badge-cyan" style="margin-left:8px">${we.category.toUpperCase()}</span>
        </div>
        <button class="btn btn-outline btn-sm" onclick="removeExerciseFromSession(${ei})">✕ Remove</button>
      </div>

      <table class="sets-table">
        <thead>
          <tr>
            <th>Set</th>
            <th>Weight (kg)</th>
            <th>Reps</th>
            <th>Done</th>
          </tr>
        </thead>
        <tbody>
          ${we.sets.map((s, si) => `
            <tr>
              <td style="font-weight:700">Set ${s.set_number}</td>
              <td><input type="number" step="2.5" min="0" class="input-num" value="${s.weight_kg}" onchange="updateSetVal(${ei}, ${si}, 'weight_kg', this.value)"></td>
              <td><input type="number" step="1" min="1" class="input-num" value="${s.reps}" onchange="updateSetVal(${ei}, ${si}, 'reps', this.value)"></td>
              <td><button class="chk-btn ${s.is_completed ? 'checked' : ''}" onclick="toggleSetCompletion(${ei}, ${si})">✓</button></td>
            </tr>
          `).join('')}
        </tbody>
      </table>

      <button class="btn btn-outline btn-sm style-top-gap" onclick="addSetToExercise(${ei})">+ Add Set</button>
    </div>
  `).join('');
}

function updateSetVal(ei, si, field, val) {
  activeSessionExercises[ei].sets[si][field] = parseFloat(val) || 0;
}

function toggleSetCompletion(ei, si) {
  const current = activeSessionExercises[ei].sets[si].is_completed;
  activeSessionExercises[ei].sets[si].is_completed = !current;
  renderActiveWorkoutBuilder();

  // If newly checked, trigger Rest Timer!
  if (!current) {
    startRestTimer(90);
    triggerToast('⏱️ Set Completed! 90s Rest Timer Started.');
  }
}

// REST TIMER IMPLEMENTATION
function startRestTimer(seconds = 90) {
  stopRestTimer();
  restTimerSecondsLeft = seconds;
  isRestTimerPaused = false;
  document.getElementById('rest-timer-bar').style.display = 'flex';
  updateRestTimerClockDisplay();

  restTimerInterval = setInterval(() => {
    if (!isRestTimerPaused) {
      restTimerSecondsLeft--;
      updateRestTimerClockDisplay();
      if (restTimerSecondsLeft <= 0) {
        stopRestTimer();
        triggerToast('🔔 REST TIME IS UP! Get ready for your next set! 🏋️');
      }
    }
  }, 1000);
}

function updateRestTimerClockDisplay() {
  const m = Math.floor(restTimerSecondsLeft / 60);
  const s = restTimerSecondsLeft % 60;
  const str = `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
  document.getElementById('rest-timer-clock').textContent = str;
}

function addRestTimerSeconds(sec) {
  restTimerSecondsLeft += sec;
  updateRestTimerClockDisplay();
}

function pauseRestTimer() {
  isRestTimerPaused = !isRestTimerPaused;
  const btn = document.getElementById('btn-rest-pause');
  if (btn) btn.textContent = isRestTimerPaused ? 'Resume' : 'Pause';
}

function stopRestTimer() {
  if (restTimerInterval) clearInterval(restTimerInterval);
  restTimerInterval = null;
  document.getElementById('rest-timer-bar').style.display = 'none';
}

function addSetToExercise(ei) {
  const sets = activeSessionExercises[ei].sets;
  const lastSet = sets[sets.length - 1] || { weight_kg: 60.0, reps: 10 };
  sets.push({ set_number: sets.length + 1, weight_kg: lastSet.weight_kg, reps: lastSet.reps, is_completed: false });
  renderActiveWorkoutBuilder();
}

function removeExerciseFromSession(ei) {
  activeSessionExercises.splice(ei, 1);
  renderActiveWorkoutBuilder();
}

async function finishCurrentWorkout() {
  if (activeSessionExercises.length === 0) {
    triggerToast('Add at least one exercise to your session!', true);
    return;
  }

  const payload = {
    name: `Workout ${new Date().toLocaleDateString()}`,
    notes: 'Logged via FitForge Professional Studio',
    exercises: activeSessionExercises.map((we, idx) => ({
      exercise_id: we.exercise_id,
      order_index: idx,
      sets: we.sets.map(s => ({
        set_number: s.set_number,
        weight_kg: s.weight_kg,
        reps: s.reps,
        is_completed: s.is_completed
      }))
    }))
  };

  try {
    await requestAPI('/api/workouts', 'POST', payload);
    triggerToast('🎉 Session Completed & Saved! PRs Auto-Calculated.');
    activeSessionExercises = [];
    stopRestTimer();
    renderActiveWorkoutBuilder();
    await renderWorkoutHistoryTable();
    await loadDashboardView();
  } catch (err) {
    triggerToast('Error saving workout session.', true);
  }
}

async function renderWorkoutHistoryTable() {
  const container = document.getElementById('workout-history-table-container');
  if (!container) return;

  try {
    const workouts = await requestAPI('/api/workouts', 'GET');
    if (!workouts || workouts.length === 0) {
      container.innerHTML = `<div class="empty-state-box">No logged workout sessions found.</div>`;
      return;
    }

    container.innerHTML = `
      <div style="display:flex;flex-direction:column;gap:.6rem">
        ${workouts.map(w => `
          <div class="ex-item-card">
            <div>
              <div style="font-weight:700">🏋️ ${w.name}</div>
              <div class="food-meta">${w.exercises ? w.exercises.length : 0} Exercise(s) &nbsp;|&nbsp; Started: ${formatDate(w.started_at)}</div>
            </div>
            <span class="badge-emerald">${w.status.toUpperCase()}</span>
          </div>
        `).join('')}
      </div>
    `;
  } catch (err) {}
}

// ----------------------------------------------------
// TAB 3: NUTRITION & MACRO HUB
// ----------------------------------------------------
async function loadFoodsDatabase() {
  try {
    masterFoods = await requestAPI('/api/nutrition/foods', 'GET', null, false);
  } catch (err) {}
}

async function loadNutritionTabState() {
  try {
    const logs = await requestAPI('/api/nutrition/logs', 'GET');
    todayLoggedMeals = logs || [];
    calculateAndRenderMacros();
    renderMealLogsGrouped();
  } catch (err) {}
}

function calculateAndRenderMacros() {
  let totals = { cal: 0, prot: 0, carbs: 0, fat: 0, fiber: 0 };

  todayLoggedMeals.forEach(log => {
    const f = log.food;
    if (!f) return;
    const servings = log.servings || 1;
    const ratio = servings * (f.serving_size_g / 100);

    totals.cal += (f.calories || 0) * ratio;
    totals.prot += (f.protein_g || 0) * ratio;
    totals.carbs += (f.carbs_g || 0) * ratio;
    totals.fat += (f.fat_g || 0) * ratio;
    totals.fiber += (f.fiber_g || 0) * ratio;
  });

  document.getElementById('dash-cal-val').innerHTML = `${Math.round(totals.cal).toLocaleString()} <span class="unit">kcal</span>`;
  document.getElementById('dash-prot-val').innerHTML = `${totals.prot.toFixed(1)} <span class="unit">g</span>`;
  document.getElementById('macro-hero-cal').innerHTML = `${Math.round(totals.cal).toLocaleString()} <span class="unit">kcal</span>`;
  document.getElementById('macro-hero-prot').innerHTML = `${totals.prot.toFixed(1)} <span class="unit">g</span>`;
  document.getElementById('macro-hero-carbs').innerHTML = `${totals.carbs.toFixed(1)} <span class="unit">g</span>`;
  document.getElementById('macro-hero-fat').innerHTML = `${totals.fat.toFixed(1)} <span class="unit">g</span>`;
  document.getElementById('macro-hero-fiber').innerHTML = `${totals.fiber.toFixed(1)} <span class="unit">g</span>`;

  const calTarget = userProfile && userProfile.calorie_target ? userProfile.calorie_target : 2500;
  const protTarget = userProfile && userProfile.protein_target_g ? userProfile.protein_target_g : 175;
  const carbTarget = calTarget * 0.45 / 4;
  const fatTarget = calTarget * 0.25 / 9;

  setProgressBarWidth('dash-cal-bar', totals.cal, calTarget);
  setProgressBarWidth('dash-prot-bar', totals.prot, protTarget);
  setProgressBarWidth('macro-hero-cal-fill', totals.cal, calTarget);
  setProgressBarWidth('macro-hero-prot-fill', totals.prot, protTarget);
  setProgressBarWidth('macro-hero-carbs-fill', totals.carbs, carbTarget);
  setProgressBarWidth('macro-hero-fat-fill', totals.fat, fatTarget);
  setProgressBarWidth('macro-hero-fiber-fill', totals.fiber, 35);
}

function setProgressBarWidth(elId, val, target) {
  const el = document.getElementById(elId);
  if (!el) return;
  const pct = Math.min(100, Math.round((val / (target || 1)) * 100));
  el.style.width = `${pct}%`;
}

function renderMealLogsGrouped() {
  const container = document.getElementById('meal-logs-by-category');
  if (!container) return;

  if (todayLoggedMeals.length === 0) {
    container.innerHTML = `<div class="empty-state-box">No meals logged today. Click "+ Log Food Item" above!</div>`;
    return;
  }

  const categories = ['breakfast', 'lunch', 'dinner', 'snack', 'drink'];
  const icons = { breakfast: '🍳', lunch: '🥗', dinner: '🥩', snack: '🍎', drink: '🥤' };

  container.innerHTML = categories.map(cat => {
    const categoryLogs = todayLoggedMeals.filter(l => l.meal_type.toLowerCase() === cat);
    if (categoryLogs.length === 0) return '';

    return `
      <div class="meal-category-group">
        <div class="meal-group-title">${icons[cat]} ${cat.toUpperCase()}</div>
        ${categoryLogs.map(l => {
          const f = l.food;
          if (!f) return '';
          const ratio = l.servings * (f.serving_size_g / 100);
          const cal = Math.round((f.calories || 0) * ratio);
          const prot = ((f.protein_g || 0) * ratio).toFixed(1);
          const carb = ((f.carbs_g || 0) * ratio).toFixed(1);
          const fat = ((f.fat_g || 0) * ratio).toFixed(1);

          return `
            <div class="food-log-row">
              <div>
                <div style="font-weight:700">${f.name}</div>
                <div class="food-meta">${l.servings} serving(s) • ${cal} kcal | ${prot}g P • ${carb}g C • ${fat}g F</div>
              </div>
            </div>
          `;
        }).join('')}
      </div>
    `;
  }).join('');
}

// Food Modal
function openFoodModal() {
  openModal('modal-food-search');
  document.getElementById('food-modal-search-input').value = '';
  switchFoodModalTab('search');
  handleFoodModalSearch();
}

function switchFoodModalTab(tab) {
  document.getElementById('modal-food-tab-search').style.display = tab === 'search' ? 'block' : 'none';
  document.getElementById('modal-food-tab-custom').style.display = tab === 'custom' ? 'block' : 'none';
  document.getElementById('tab-btn-search-food').classList.toggle('active', tab === 'search');
  document.getElementById('tab-btn-custom-food').classList.toggle('active', tab === 'custom');
  document.getElementById('modal-food-footer').style.display = tab === 'search' ? 'flex' : 'none';
}

function handleFoodModalSearch() {
  const query = (document.getElementById('food-modal-search-input')?.value || '').toLowerCase();
  const list = query ? masterFoods.filter(f => f.name.toLowerCase().includes(query)) : masterFoods;

  const container = document.getElementById('food-modal-search-results');
  container.innerHTML = list.map(f => `
    <div class="food-row-item ${selectedFoodForLog && selectedFoodForLog.id === f.id ? 'selected' : ''}" onclick="selectFoodItemForLog(${f.id})">
      <div>
        <div style="font-weight:700">${f.name}</div>
        <div class="food-meta">${f.serving_size_g}g serving</div>
      </div>
      <div style="text-align:right">
        <div style="font-weight:700;color:var(--cyan-main)">${f.calories} kcal</div>
        <div class="food-meta">${f.protein_g}g P • ${f.carbs_g}g C • ${f.fat_g}g F</div>
      </div>
    </div>
  `).join('') || `<div class="empty-state-box">No food items matching query.</div>`;
}

function selectFoodItemForLog(foodId) {
  selectedFoodForLog = masterFoods.find(f => f.id === foodId);
  if (!selectedFoodForLog) return;

  document.getElementById('selected-food-details-box').style.display = 'block';
  document.getElementById('selected-food-title-text').textContent = `Selected: ${selectedFoodForLog.name}`;
  document.getElementById('btn-confirm-log-food').style.display = 'inline-flex';
  updateFoodMacroPreview();
  handleFoodModalSearch();
}

function updateFoodMacroPreview() {
  if (!selectedFoodForLog) return;
  const servings = parseFloat(document.getElementById('log-food-servings-input').value) || 1.0;
  const ratio = servings * (selectedFoodForLog.serving_size_g / 100);

  const cal = Math.round(selectedFoodForLog.calories * ratio);
  const prot = (selectedFoodForLog.protein_g * ratio).toFixed(1);
  const carbs = (selectedFoodForLog.carbs_g * ratio).toFixed(1);
  const fat = (selectedFoodForLog.fat_g * ratio).toFixed(1);

  document.getElementById('selected-food-macro-preview').innerHTML =
    `<strong>Calculated Macros (${servings} serving):</strong> ${cal} kcal | Protein: ${prot}g | Carbs: ${carbs}g | Fats: ${fat}g`;
}

async function submitLogFood() {
  if (!selectedFoodForLog) return;

  const payload = {
    food_id: selectedFoodForLog.id,
    meal_type: document.getElementById('log-meal-category-select').value,
    servings: parseFloat(document.getElementById('log-food-servings-input').value) || 1.0
  };

  try {
    await requestAPI('/api/nutrition/logs', 'POST', payload);
    triggerToast('✅ Food Logged Successfully!');
    closeModal('modal-food-search');
    selectedFoodForLog = null;
    await loadNutritionTabState();
  } catch (err) {
    triggerToast('Error logging food item.', true);
  }
}

async function handleCreateCustomFood(e) {
  e.preventDefault();
  const payload = {
    name: document.getElementById('cf-name').value.trim(),
    serving_size_g: parseFloat(document.getElementById('cf-serving').value) || 100.0,
    calories: parseFloat(document.getElementById('cf-calories').value) || 0,
    protein_g: parseFloat(document.getElementById('cf-protein').value) || 0,
    carbs_g: parseFloat(document.getElementById('cf-carbs').value) || 0,
    fat_g: parseFloat(document.getElementById('cf-fat').value) || 0,
    fiber_g: 0.0
  };

  try {
    const createdFood = await requestAPI('/api/nutrition/foods', 'POST', payload);
    masterFoods.push(createdFood);
    triggerToast(`Custom food "${createdFood.name}" saved!`);
    switchFoodModalTab('search');
    selectFoodItemForLog(createdFood.id);
  } catch (err) {
    triggerToast('Error saving custom food.', true);
  }
}

// Hydration & Sleep
function openWaterModal() { openModal('modal-water-input'); }

async function addWaterMl(amountMl) {
  todayWaterVolumeMl += amountMl;
  const displayHtml = `${todayWaterVolumeMl.toLocaleString()} <span class="unit">ml</span>`;
  const dashEl = document.getElementById('dash-water-val');
  const cardEl = document.getElementById('water-card-display');
  if (dashEl) dashEl.innerHTML = displayHtml;
  if (cardEl) cardEl.innerHTML = displayHtml;
  setProgressBarWidth('dash-water-bar', todayWaterVolumeMl, 3000);
  const fillBar = document.getElementById('water-fill-bar');
  if (fillBar) fillBar.style.width = Math.min(100, Math.round((todayWaterVolumeMl / 3000) * 100)) + '%';

  try {
    await requestAPI('/api/nutrition/water', 'POST', { amount_ml: amountMl });
    triggerToast(`Logged +${amountMl} ml water`);
  } catch (err) {}
}

async function submitCustomWater() {
  const ml = parseFloat(document.getElementById('water-custom-ml-input').value) || 500;
  await addWaterMl(ml);
  closeModal('modal-water-input');
}

async function handleSleepSubmit(e) {
  e.preventDefault();
  const hours = parseFloat(document.getElementById('sleep-input-hours').value);
  if (!hours || hours <= 0) return;

  const payload = {
    duration_hours: hours,
    quality_rating: parseInt(document.getElementById('sleep-input-quality').value) || null,
  };

  try {
    await requestAPI('/api/nutrition/sleep', 'POST', payload);
    triggerToast('😴 Sleep & Recovery logged!');
  } catch (err) {
    triggerToast('Error saving sleep entry.', true);
  }
}

// ----------------------------------------------------
// TAB 4: BODY & PHOTOS
// ----------------------------------------------------
async function loadProgressTabState() {
  await refreshProfile();
  try {
    const measurements = await requestAPI('/api/progress/body', 'GET');
    renderWeightTrendSVGChart(measurements);
  } catch (err) {}
  await loadProgressPhotos();
}

async function handleBodyMeasurementSubmit(e) {
  e.preventDefault();
  const payload = {
    weight_kg: parseFloat(document.getElementById('bm-input-weight').value) || null,
    body_fat_pct: parseFloat(document.getElementById('bm-input-fat').value) || null,
    waist_cm: parseFloat(document.getElementById('bm-input-waist').value) || null,
    chest_cm: parseFloat(document.getElementById('bm-input-chest').value) || null,
  };

  try {
    await requestAPI('/api/progress/body', 'POST', payload);
    triggerToast('📏 Body Measurement Saved!');
    await loadProgressTabState();
  } catch (err) {
    triggerToast('Error saving measurements.', true);
  }
}

async function handlePhotoUpload(e) {
  e.preventDefault();
  const cat = document.getElementById('photo-category-select').value;
  const fileInput = document.getElementById('photo-file-input');
  if (!fileInput.files || fileInput.files.length === 0) return;

  const formData = new FormData();
  formData.append('category', cat);
  formData.append('file', fileInput.files[0]);

  try {
    const res = await fetch('/api/progress/photos', {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${authToken}` },
      body: formData
    });
    if (!res.ok) throw new Error('Upload failed');
    triggerToast('📸 Progress Photo Uploaded!');
    fileInput.value = '';
    await loadProgressPhotos();
  } catch (err) {
    triggerToast('Error uploading progress photo.', true);
  }
}

async function loadProgressPhotos() {
  const container = document.getElementById('progress-photo-gallery');
  if (!container) return;

  try {
    const photos = await requestAPI('/api/progress/photos', 'GET');
    if (!photos || photos.length === 0) {
      container.innerHTML = `<div class="empty-state-box" style="grid-column: 1 / -1;">No progress photos uploaded yet. Upload your first photo above!</div>`;
      return;
    }

    container.innerHTML = photos.map(p => `
      <div class="photo-card">
        <img src="${p.file_path}" alt="${p.category} progress photo" />
        <div class="photo-card-info">${p.category.replace('_', ' ')} • ${formatDate(p.taken_at)}</div>
      </div>
    `).join('');
  } catch (err) {}
}

function renderWeightTrendSVGChart(bms) {
  const validData = (bms || []).filter(b => b.weight_kg).reverse().slice(-15);
  const emptyNotice = document.getElementById('weight-chart-empty');
  const svg = document.getElementById('weight-chart-svg');

  if (validData.length < 2) {
    emptyNotice.style.display = 'block';
    svg.style.display = 'none';
    return;
  }

  emptyNotice.style.display = 'none';
  svg.style.display = 'block';

  const W = 900, H = 240, PAD = 40;
  const weights = validData.map(b => b.weight_kg);
  const minW = Math.min(...weights) - 1;
  const maxW = Math.max(...weights) + 1;

  const getX = i => PAD + i * ((W - PAD * 2) / (validData.length - 1));
  const getY = val => H - PAD - ((val - minW) / (maxW - minW)) * (H - PAD * 2);

  const points = validData.map((b, i) => `${getX(i)},${getY(b.weight_kg)}`).join(' ');
  const areaPath = `M ${getX(0)},${getY(validData[0].weight_kg)} ` +
    validData.slice(1).map((b, i) => `L ${getX(i + 1)},${getY(b.weight_kg)}`).join(' ') +
    ` L ${getX(validData.length - 1)},${H - PAD} L ${getX(0)},${H - PAD} Z`;

  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  svg.innerHTML = `
    <defs>
      <linearGradient id="chartGrad" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="#00f2fe" stop-opacity="0.35"/>
        <stop offset="100%" stop-color="#00f2fe" stop-opacity="0.0"/>
      </linearGradient>
    </defs>
    <path d="${areaPath}" fill="url(#chartGrad)" />
    <polyline points="${points}" fill="none" stroke="#00f2fe" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
    ${validData.map((b, i) => `
      <circle cx="${getX(i)}" cy="${getY(b.weight_kg)}" r="5" fill="#00f2fe"/>
      <text x="${getX(i)}" y="${getY(b.weight_kg) - 12}" text-anchor="middle" font-size="12" font-weight="700" fill="#94a3b8">${b.weight_kg}kg</text>
    `).join('')}
  `;
}

// ----------------------------------------------------
// TAB 5: WORKOUT CALENDAR
// ----------------------------------------------------
async function loadCalendarView() {
  const container = document.getElementById('calendar-grid-container');
  if (!container) return;

  try {
    const workouts = await requestAPI('/api/workouts', 'GET');
    const prs = await requestAPI('/api/workouts/prs', 'GET');

    const workoutDates = new Set((workouts || []).map(w => new Date(w.started_at).toDateString()));
    const prDates = new Set((prs || []).map(p => new Date(p.achieved_at).toDateString()));

    const days = [];
    const today = new Date();
    for (let i = 27; i >= 0; i--) {
      const d = new Date(today);
      d.setDate(today.getDate() - i);
      days.push(d);
    }

    container.innerHTML = days.map(d => {
      const dateStr = d.toDateString();
      const hasW = workoutDates.has(dateStr);
      const hasPR = prDates.has(dateStr);
      const dayNum = d.getDate();

      return `
        <div class="calendar-day-cell">
          <div class="calendar-day-num">${dayNum}</div>
          <div>
            ${hasW ? `<span class="calendar-event-badge badge-workout">🏋️ Workout</span>` : ''}
            ${hasPR ? `<span class="calendar-event-badge badge-pr">🏆 PR</span>` : ''}
          </div>
        </div>
      `;
    }).join('');
  } catch (err) {}
}

// ----------------------------------------------------
// TAB 6: AI PERFORMANCE ENGINE
// ----------------------------------------------------
async function loadTrainerAnalyticsTab() {
  try {
    const overtrain = await requestAPI('/api/trainer/overtraining', 'GET');
    const widget = document.getElementById('trainer-overtrain-widget');
    if (overtrain.overtraining_risk) {
      widget.className = 'status-insight-widget status-danger';
      widget.innerHTML = `
        <div class="status-title">⚠️ High Overtraining Risk</div>
        <div class="status-body">Logged ${overtrain.sessions_this_week} heavy sessions this week. Muscle recovery index is low — schedule a deload day.</div>
      `;
    } else {
      widget.className = 'status-insight-widget status-ok';
      widget.innerHTML = `
        <div class="status-title">✅ Training Load: Balanced</div>
        <div class="status-body">${overtrain.sessions_this_week || 0} completed workout sessions this week. Recovery intervals are healthy.</div>
      `;
    }
  } catch (err) {}

  try {
    const recovery = await requestAPI('/api/trainer/recovery', 'GET');
    const widget = document.getElementById('trainer-recovery-widget');
    const sleepAvg = recovery.avg_sleep_hours;
    if (sleepAvg !== null && sleepAvg !== undefined && sleepAvg < 6.5) {
      widget.className = 'status-insight-widget status-warn';
      widget.innerHTML = `
        <div class="status-title">😴 Sleep Deprivation Alert</div>
        <div class="status-body">Avg sleep duration is ${sleepAvg}h/night. Aim for 7-9 hours for peak muscle protein synthesis.</div>
      `;
    } else {
      widget.className = 'status-insight-widget status-ok';
      widget.innerHTML = `
        <div class="status-title">💚 Optimal Readiness</div>
        <div class="status-body">Avg sleep duration: ${sleepAvg ? sleepAvg + 'h' : 'Good'}. Recovery score is primed for training.</div>
      `;
    }
  } catch (err) {}

  try {
    const weekly = await requestAPI('/api/trainer/weekly', 'GET');
    const volMap = weekly.volume_by_muscle || {};
    const container = document.getElementById('trainer-muscle-volume-list');
    if (Object.keys(volMap).length === 0) {
      container.innerHTML = `<div class="empty-state-box">Complete workout sessions to view muscle group distribution.</div>`;
    } else {
      const maxVol = Math.max(...Object.values(volMap));
      container.innerHTML = Object.entries(volMap).map(([muscle, vol]) => {
        const pct = maxVol > 0 ? Math.round((vol / maxVol) * 100) : 0;
        return `
          <div style="margin-bottom:0.75rem">
            <div style="display:flex;justify-content:space-between;font-size:0.85rem;margin-bottom:0.3rem">
              <span style="font-weight:700;text-transform:capitalize">${muscle}</span>
              <span style="font-weight:800;color:var(--cyan-main)">${vol.toLocaleString()} kg</span>
            </div>
            <div class="metric-progress"><div class="metric-bar" style="width:${pct}%;background:var(--cyan-gradient)"></div></div>
          </div>
        `;
      }).join('');
    }
  } catch (err) {}

  try {
    const summary = await requestAPI('/api/trainer/summary', 'GET');
    const n = summary.nutrition || {};
    const container = document.getElementById('trainer-nutrition-consistency');
    container.innerHTML = `
      <div class="detail-item-row"><span class="detail-label">Days Logged</span><span class="detail-val">${n.days_logged || 0}</span></div>
      <div class="detail-item-row"><span class="detail-label">Avg Daily Calories</span><span class="detail-val">${n.avg_calories || '—'} kcal</span></div>
      <div class="detail-item-row"><span class="detail-label">Avg Daily Protein</span><span class="detail-val">${n.avg_protein_g || '—'} g</span></div>
      <div class="detail-item-row"><span class="detail-label">Protein Target Hit Rate</span><span class="detail-val">${n.protein_hit_rate_pct !== null && n.protein_hit_rate_pct !== undefined ? n.protein_hit_rate_pct + '%' : '—'}</span></div>
    `;
  } catch (err) {}
}

// ----------------------------------------------------
// TAB 7: AI CHAT COACH
// ----------------------------------------------------
async function handleChatSubmit(e) {
  e.preventDefault();
  const inputEl = document.getElementById('chat-input-field');
  const text = inputEl.value.trim();
  if (!text) return;

  appendChatMessage(text, 'user');
  inputEl.value = '';

  try {
    const res = await requestAPI('/api/ai/chat', 'POST', { question: text });
    appendChatMessage(res.answer, 'coach');
  } catch (err) {
    appendChatMessage('Apologies, I encountered an issue accessing your records.', 'coach');
  }
}

function sendPresetPrompt(promptText) {
  document.getElementById('chat-input-field').value = promptText;
  handleChatSubmit(new Event('submit'));
}

function appendChatMessage(msgText, sender) {
  const container = document.getElementById('chat-messages-container');
  if (!container) return;

  const msgDiv = document.createElement('div');
  msgDiv.className = `chat-msg ${sender}`;
  msgDiv.innerHTML = `
    <div class="chat-avatar">${sender === 'coach' ? '🧠' : '👤'}</div>
    <div class="chat-bubble">${msgText.replace(/\n/g, '<br>')}</div>
  `;

  container.appendChild(msgDiv);
  container.scrollTop = container.scrollHeight;
}

// AI WORKOUT GENERATOR MODAL
function openAIGeneratorModal() { openModal('modal-ai-generator'); }

async function handleAIGeneratorSubmit(e) {
  e.preventDefault();
  const payload = {
    goal: document.getElementById('gen-goal-select').value,
    days_per_week: parseInt(document.getElementById('gen-days-input').value) || 4,
    duration_min: parseInt(document.getElementById('gen-duration-input').value) || 60,
    equipment: document.getElementById('gen-equipment-select').value,
    experience: 'intermediate'
  };

  try {
    const plan = await requestAPI('/api/ai/workout-generator', 'POST', payload);
    renderAIGeneratedPlan(plan);
  } catch (err) {
    triggerToast('Error generating AI routine.', true);
  }
}

function renderAIGeneratedPlan(plan) {
  const container = document.getElementById('ai-generator-results-box');
  container.style.display = 'block';

  container.innerHTML = `
    <div style="background:rgba(0,242,254,0.06);border:1px solid var(--cyan-main);padding:1rem;border-radius:var(--radius-md)">
      <h4 style="color:var(--cyan-main);margin-bottom:0.5rem">${plan.title}</h4>
      <p style="font-size:0.82rem;color:var(--text-muted);margin-bottom:1rem">Target: ${plan.goal.replace('_',' ')} • Duration: ${plan.equipment}</p>

      <div style="display:flex;flex-direction:column;gap:1rem">
        ${plan.schedule.map(d => `
          <div class="builder-ex-card">
            <div style="font-weight:800;color:var(--emerald-main);margin-bottom:0.4rem">${d.day}: ${d.title}</div>
            ${d.exercises.map(ex => `
              <div style="font-size:0.85rem;padding:0.25rem 0;border-bottom:1px solid rgba(255,255,255,0.03)">
                • <strong>${ex.exercise_name}</strong> — ${ex.sets} sets × ${ex.reps} reps (${ex.rest_seconds}s rest)
              </div>
            `).join('')}
          </div>
        `).join('')}
      </div>
    </div>
  `;
}

// ----------------------------------------------------
// TAB 8: REPORTS & EXPORT
// ----------------------------------------------------
async function loadReportsView() {
  try {
    const weekly = await requestAPI('/api/reports/weekly', 'GET');
    const t = weekly.training;
    const n = weekly.nutrition;
    const r = weekly.recovery;
    const w = weekly.weight_change;

    document.getElementById('weekly-report-view').innerHTML = `
      <div class="report-section-card">
        <div class="report-section-title">Training</div>
        <div class="report-stat-row"><span class="report-stat-label">Workouts Completed</span><span class="report-stat-val emerald">${t.workouts_completed} sessions</span></div>
        <div class="report-stat-row"><span class="report-stat-label">Total Volume Lifted</span><span class="report-stat-val cyan">${(t.total_volume_kg || 0).toLocaleString()} kg</span></div>
        <div class="report-stat-row"><span class="report-stat-label">PRs Achieved</span><span class="report-stat-val gold">${t.prs_achieved_count} PR(s)</span></div>
        <div class="report-stat-row"><span class="report-stat-label">Most Trained Muscle</span><span class="report-stat-val">${t.most_trained_muscle || '—'}</span></div>
      </div>
      <div class="report-section-card">
        <div class="report-section-title">Nutrition</div>
        <div class="report-stat-row"><span class="report-stat-label">Days Logged</span><span class="report-stat-val">${n.days_logged || 0} days</span></div>
        <div class="report-stat-row"><span class="report-stat-label">Avg Daily Calories</span><span class="report-stat-val cyan">${n.avg_calories || '—'} kcal</span></div>
        <div class="report-stat-row"><span class="report-stat-label">Avg Daily Protein</span><span class="report-stat-val emerald">${n.avg_protein_g || '—'} g</span></div>
        <div class="report-stat-row"><span class="report-stat-label">Protein Hit Rate</span><span class="report-stat-val">${n.protein_hit_rate_pct !== null && n.protein_hit_rate_pct !== undefined ? n.protein_hit_rate_pct + '%' : '—'}</span></div>
      </div>
      <div class="report-section-card">
        <div class="report-section-title">Recovery &amp; Body</div>
        <div class="report-stat-row"><span class="report-stat-label">Avg Sleep Duration</span><span class="report-stat-val">${r.avg_sleep_hours ? r.avg_sleep_hours + ' h/night' : '—'}</span></div>
        <div class="report-stat-row"><span class="report-stat-label">Weight Trend</span><span class="report-stat-val">${w.direction || '—'} ${w.change_kg ? '(' + w.change_kg + ' kg)' : ''}</span></div>
      </div>
      <div class="report-verdict-card" style="grid-column: 1 / -1">
        <div class="report-verdict-label">AI COACH VERDICT — ${weekly.period.toUpperCase()}</div>
        <div class="report-verdict-text">${weekly.ai_coach_verdict}</div>
      </div>
    `;
  } catch (err) {
    const el = document.getElementById('weekly-report-view');
    if (el) el.innerHTML = '<div class="report-loading">Could not load weekly report. Try logging some workouts and meals first.</div>';
  }

  try {
    const monthly = await requestAPI('/api/reports/monthly', 'GET');
    const wChange = monthly.weight_change_kg >= 0 ? '+' + monthly.weight_change_kg : monthly.weight_change_kg;

    document.getElementById('monthly-report-view').innerHTML = `
      <div class="report-section-card">
        <div class="report-section-title">Training Volume</div>
        <div class="report-stat-row"><span class="report-stat-label">Workouts Completed</span><span class="report-stat-val emerald">${monthly.workouts_completed} sessions</span></div>
        <div class="report-stat-row"><span class="report-stat-label">PRs Unlocked</span><span class="report-stat-val gold">${monthly.prs_achieved} PR(s)</span></div>
        <div class="report-stat-row"><span class="report-stat-label">Consistency Score</span><span class="report-stat-val cyan">${monthly.consistency_score}</span></div>
      </div>
      <div class="report-section-card">
        <div class="report-section-title">Body Composition</div>
        <div class="report-stat-row"><span class="report-stat-label">Starting Weight</span><span class="report-stat-val">${monthly.starting_weight_kg ? monthly.starting_weight_kg + ' kg' : '—'}</span></div>
        <div class="report-stat-row"><span class="report-stat-label">Ending Weight</span><span class="report-stat-val">${monthly.ending_weight_kg ? monthly.ending_weight_kg + ' kg' : '—'}</span></div>
        <div class="report-stat-row"><span class="report-stat-label">Net Weight Change</span><span class="report-stat-val ${monthly.weight_change_kg > 0 ? 'cyan' : monthly.weight_change_kg < 0 ? 'emerald' : ''}">${wChange} kg</span></div>
      </div>
      <div class="report-verdict-card" style="grid-column: 1 / -1">
        <div class="report-verdict-label">AI COACH VERDICT — ${monthly.period.toUpperCase()}</div>
        <div class="report-verdict-text">${monthly.ai_coach_verdict}</div>
      </div>
    `;
  } catch (err) {
    const el = document.getElementById('monthly-report-view');
    if (el) el.innerHTML = '<div class="report-loading">Could not load monthly report. Keep logging to unlock comprehensive reports!</div>';
  }
}

// ----------------------------------------------------
// UTILITIES & MODAL API
// ----------------------------------------------------
function openModal(id) {
  const el = document.getElementById(id);
  if (el) el.classList.add('open');
}
function closeModal(id) {
  const el = document.getElementById(id);
  if (el) el.classList.remove('open');
}

function triggerToast(msg, isError = false) {
  const el = document.getElementById('toast-notification');
  if (!el) return;
  el.textContent = msg;
  el.style.borderColor = isError ? '#ff5252' : 'var(--emerald-main)';
  el.style.color = isError ? '#ff5252' : 'var(--emerald-main)';
  el.classList.add('show');
  setTimeout(() => el.classList.remove('show'), 3000);
}

function formatDate(isoStr) {
  if (!isoStr) return '—';
  const d = new Date(isoStr);
  return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
}

async function requestAPI(endpoint, method = 'GET', body = null, requireAuth = true) {
  const headers = { 'Content-Type': 'application/json' };
  if (requireAuth && authToken) headers['Authorization'] = `Bearer ${authToken}`;

  const config = { method, headers };
  if (body) config.body = JSON.stringify(body);

  const res = await fetch(API_BASE + endpoint, config);
  if (res.status === 401 && requireAuth) {
    executeLogout();
    throw new Error('Unauthorized');
  }
  if (!res.ok) {
    const errorText = await res.text();
    throw new Error(errorText || res.statusText);
  }
  return res.json();
}
