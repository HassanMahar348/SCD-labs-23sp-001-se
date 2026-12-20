/* ================= PORTAL DATA (Replicated from UITU eDU SMARTZ) ================= */
const COURSES = [
  {
    code: 'CSE-498',
    title: 'Final Year Project - I',
    section: 'Fall 2026-22SP-BS SE-CSE-498-F-8842',
    room: 'Auditorium',
    instructor: 'To be Confirmed',
    day: 'Saturday',
    timings: '19:00-19:55',
    cr: 3,
    type: 'Core',
    attendance: 0,
    lmsId: 8842
  },
  {
    code: 'CNS-303 (P)',
    title: 'Cloud Computing Fundamentals(P)',
    section: 'Fall 2026-23FA-BS SE-CNS-303 (P)-A-8805',
    room: 'COMPUTING LAB-VII',
    instructor: 'Zeeshan Saleem Khan',
    day: 'Thursday',
    timings: '11:30-14:25',
    cr: 1,
    type: 'Lab',
    attendance: 91,
    lmsId: 8805
  },
  {
    code: 'CNS-303',
    title: 'Cloud Computing Fundamentals',
    section: 'Fall 2026-23FA-BS SE-CNS-303-A-8775',
    room: 'R-302',
    instructor: 'Zeeshan Saleem Khan',
    day: 'Friday',
    timings: '14:30-15:25, 15:30-16:25',
    cr: 2,
    type: 'Core',
    attendance: 41,
    lmsId: 8775
  },
  {
    code: 'CSE-303',
    title: 'Software Quality Engineering',
    section: 'Fall 2026-23FA-BS SE-CSE-303-A-8771',
    room: 'R-402',
    instructor: 'Dr. Salman',
    day: 'Thursday',
    timings: '08:30-09:25, 09:30-10:25, 10:30-11:25',
    cr: 3,
    type: 'Core',
    attendance: 30,
    lmsId: 8771
  },
  {
    code: 'MSC-301',
    title: 'Technopreneurship',
    section: 'Fall 2026-23FA-BS SE-MSC-301-A-8770',
    room: 'Lecture Hall-B',
    instructor: 'Visiting Faculty',
    day: 'Tuesday',
    timings: '14:30-15:25, 15:30-16:25, 16:30-17:25',
    cr: 3,
    type: 'Elective',
    attendance: 25,
    lmsId: 8770
  },
  {
    code: 'CSE-301 (P)',
    title: 'Software Construction and Development',
    section: 'Fall 2026-24SP-BS SE-CSE-301 (P)-A-8752',
    room: 'Communication System Lab',
    instructor: 'Talha Ahmed',
    day: 'Monday',
    timings: '14:30-17:25',
    cr: 1,
    type: 'Lab',
    attendance: 83,
    lmsId: 8752
  },
  {
    code: 'CSE-301',
    title: 'Software Construction and Development',
    section: 'Fall 2026-24SP-BS SE-CSE-301-A-8759',
    room: 'COMPUTING LAB-LIBRARY',
    instructor: 'Usman Waheed',
    day: 'Thursday',
    timings: '15:30-16:25, 16:30-17:25',
    cr: 2,
    type: 'Core',
    attendance: 45,
    lmsId: 8759
  },
  {
    code: 'CSE-304',
    title: 'Software Project Management',
    section: 'Fall 2026-24SP-BS SE-CSE-304-A-8747',
    room: 'R-303',
    instructor: 'Mujeeb Ur Rehman',
    day: 'Monday',
    timings: '08:30-09:25, 09:30-10:25, 10:30-11:25',
    cr: 3,
    type: 'Core',
    attendance: 27,
    lmsId: 8747
  }
];

const GPA_HISTORY = [
  { term: 'Spring 2023', gpa: 1.20 },
  { term: 'Fall 2023', gpa: 1.25 },
  { term: 'Spring 2024', gpa: 1.08 },
  { term: 'Fall 2024', gpa: 1.28 },
  { term: 'Summer 2024', gpa: 2.67 },
  { term: 'Spring 2025', gpa: 2.05 },
  { term: 'Fall 2025', gpa: 2.81 },
  { term: 'Spring 2026', gpa: 2.04 }
];

const ACTIVITY_LOGS = [
  { time: '19-12 04:29', text: 'Login Details : Student Logged In' },
  { time: '19-12 04:12', text: 'Login Details : Student Logged Out' },
  { time: '19-12 04:00', text: 'Login Details : Student Logged In' },
  { time: '18-12 10:48', text: 'Login Details : Student Logged In' },
  { time: '18-12 03:59', text: 'Login Details : Student Logged In' },
  { time: '17-12 09:48', text: 'Login Details : Student Logged In' },
  { time: '15-12 06:52', text: 'Login Details : Student Logged In' },
  { time: '12-12 01:53', text: 'Login Details : Student Logged In' }
];

const LEDGER = [
  { desc: 'Advance (0000144407)', nature: 'Tuition Fee', session: 'Fall 2026', date: '27 Nov 2026', chg: 0, amt: -64812, bal: 0 },
  { desc: 'Advance (0000143589)', nature: 'Tuition Fee', session: 'Fall 2026', date: '25 Oct 2026', chg: 0, amt: -64814, bal: 64812 },
  { desc: 'Fee structure', nature: 'Co Curricular Fee', session: 'Fall 2026', date: '28 Sep 2026', chg: 1000, amt: 0, bal: 129626 },
  { desc: 'Fee structure', nature: 'Exam Only Fee', session: 'Fall 2026', date: '28 Sep 2026', chg: 6000, amt: 0, bal: 128626 },
  { desc: 'Fee structure', nature: 'Installment Fee', session: 'Fall 2026', date: '28 Sep 2026', chg: 3000, amt: 0, bal: 122626 },
  { desc: 'Fee structure', nature: 'Semester Charges', session: 'Fall 2026', date: '28 Sep 2026', chg: 3000, amt: 0, bal: 119626 },
  { desc: 'Advance (0000142233)', nature: 'Tuition Fee', session: 'Fall 2026', date: '28 Sep 2026', chg: 0, amt: -64814, bal: 116626 },
  { desc: 'Fee structure', nature: 'Tuition Fee', session: 'Fall 2026', date: '28 Sep 2026', chg: 181440, amt: 0, bal: 181440 },
  { desc: 'Advance (0000134544)', nature: 'Installment Fee', session: 'Spring 2026', date: '05 May 2026', chg: 0, amt: -52853, bal: 0 },
  { desc: 'Fee structure', nature: 'Tuition Fee', session: 'Spring 2026', date: '10 Mar 2026', chg: 146560, amt: 0, bal: 93707 },
  { desc: 'Advance (0000127286)', nature: 'Installment Fee', session: 'Fall 2025', date: '01 Dec 2025', chg: 0, amt: -44913, bal: 0 },
  { desc: 'Fee structure', nature: 'Tuition Fee', session: 'Fall 2025', date: '20 Sep 2025', chg: 128240, amt: 0, bal: 128240 },
  { desc: 'Fee structure', nature: 'Tuition Fee', session: 'Spring 2025', date: '10 Mar 2025', chg: 116480, amt: 0, bal: 76987 },
  { desc: 'Fee structure', nature: 'Tuition Fee', session: 'Fall 2024', date: '20 Sep 2024', chg: 141440, amt: 0, bal: 141440 },
  { desc: 'Fee structure', nature: 'Tuition Fee', session: 'Summer 2024', date: '20 Jul 2024', chg: 49920, amt: 0, bal: -4000 },
  { desc: 'Fee structure', nature: 'Tuition Fee', session: 'Spring 2024', date: '26 Feb 2024', chg: 98280, amt: 0, bal: 97280 },
  { desc: 'Fee structure', nature: 'Tuition Fee', session: 'Fall 2023', date: '13 Oct 2023', chg: 83160, amt: 0, bal: -9000 },
  { desc: 'Advance (0000082484)', nature: 'Tuition Fee', session: 'Spring 2023', date: '01 Mar 2023', chg: 0, amt: -138250, bal: -138250 }
];

const GRADE_SCALE = {
  'A': 4.0,
  'A-': 3.7,
  'B+': 3.3,
  'B': 3.0,
  'B-': 2.7,
  'C+': 2.3,
  'C': 2.0,
  'D': 1.0,
  'F': 0.0
};

let todos = JSON.parse(localStorage.getItem('uitu_todos')) || [
  { text: 'Submit CSE-301 Lab 10: AI GUI Replication', done: false },
  { text: 'Prepare Final Year Project - I Proposal', done: false },
  { text: 'Complete CNS-303 Cloud Computing Lab VII', done: true }
];

let chartsInitialized = false;

/* ================= LOGIN & AUTH ================= */
let slideIdx = 0;
setInterval(() => {
  const slides = document.querySelectorAll('.login-slide');
  if (!slides.length) return;
  slides[slideIdx].classList.remove('active');
  slideIdx = (slideIdx + 1) % slides.length;
  slides[slideIdx].classList.add('active');
}, 4000);

document.getElementById('login-form').addEventListener('submit', function (e) {
  e.preventDefault();
  document.getElementById('login-view').style.display = 'none';
  document.getElementById('app-shell').style.display = 'block';
  requestAnimationFrame(initPortal);
});

function logout() {
  closeDrawers();
  document.getElementById('app-shell').style.display = 'none';
  document.getElementById('login-view').style.display = 'flex';
}

/* ================= NAVIGATION & THEME ================= */
const PAGE_TITLES = {
  dashboard: 'Dashboard',
  courses: 'Courses',
  assessment: 'Assessment Result',
  seating: 'Exam Seating Plan',
  transcript: 'Student Unofficial Transcript',
  admitcard: 'Print Admit Card',
  ledger: 'My General Ledger',
  advance: 'Student Advance Fee',
  timetable: 'Time Table',
  todolist: 'Todo List',
  attendance: 'Attendance & 75% Eligibility',
  roadmap: 'Road Map',
  changepassword: 'Change Password',
  plo: 'Student Program Outcome (PLO) Attainment',
  registration: 'Register Online (For Regular)',
  'cgpa-sim': 'CGPA Simulator & Target Predictor'
};

function navigate(pageId, linkEl) {
  document.querySelectorAll('.page-view').forEach(el => el.classList.remove('active'));
  const target = document.getElementById('view-' + pageId);
  if (target) target.classList.add('active');

  document.getElementById('page-title').textContent = PAGE_TITLES[pageId] || 'Dashboard';

  document.querySelectorAll('.aside .menu-link').forEach(el => el.classList.remove('active'));
  if (linkEl) {
    linkEl.classList.add('active');
  } else {
    const match = document.querySelector(`.aside .menu-link[data-page="${pageId}"]`);
    if (match) match.classList.add('active');
  }

  document.getElementById('sidebar').classList.remove('mobile-open');
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function toggleSubmenu(id) {
  document.getElementById(id).classList.toggle('open');
}

function toggleMobileSidebar() {
  document.getElementById('sidebar').classList.toggle('mobile-open');
}

function openDrawer(id) {
  closeDrawers();
  document.getElementById('drawer-backdrop').classList.add('show');
  document.getElementById(id).classList.add('open');
}

function closeDrawers() {
  document.getElementById('drawer-backdrop').classList.remove('show');
  document.querySelectorAll('.right-drawer').forEach(d => d.classList.remove('open'));
}

function toggleDarkMode() {
  document.body.classList.toggle('dark-mode');
  const icon = document.querySelector('#theme-toggle i');
  icon.className = document.body.classList.contains('dark-mode')
    ? 'fa-solid fa-sun text-warning'
    : 'fa-solid fa-moon';
}

/* ================= RENDER FUNCTIONS ================= */
function initPortal() {
  const dashOrder = ['CNS-303', 'CNS-303 (P)', 'CSE-498', 'CSE-301 (P)', 'CSE-301', 'CSE-304'];
  const dashCourses = COURSES.filter(c => dashOrder.includes(c.code));

  document.getElementById('dashboard-courses-body').innerHTML = dashCourses.map(c => `
    <tr class="border-bottom">
      <td class="ps-0">
        <div class="fw-bold">
          ${c.title} ${c.type === 'Lab' ? '<span class="badge badge-soft-success ms-1">Lab</span>' : ''}
        </div>
        <div class="small text-muted"><strong>Timings:</strong> ${c.day.slice(0, 3)} ${c.timings}</div>
      </td>
      <td class="text-end text-muted small fw-semibold">${c.instructor}</td>
      <td class="text-end text-muted small fw-semibold">${c.room}</td>
      <td class="text-end pe-0">
        <button
          class="btn btn-sm badge-soft-primary"
          title="Open LMS Topic ${c.lmsId}"
          onclick="alert('Opening eLMS Topic #${c.lmsId} for ${c.title}')"
        >
          <i class="fa-solid fa-graduation-cap"></i>
        </button>
      </td>
    </tr>
  `).join('');

  const actHtml = ACTIVITY_LOGS.map(a => `
    <div class="timeline-item-c">
      <span class="timeline-time">${a.time}</span>
      <span class="small fw-semibold">${a.text}</span>
    </div>
  `).join('');
  document.getElementById('dashboard-activity-list').innerHTML = actHtml;
  document.getElementById('drawer-activity-list').innerHTML = actHtml;

  renderLedger('dashboard-ledger-body');
  renderLedger('full-ledger-body');
  renderTimetable();
  renderRegistration();
  renderSimulator();
  renderAttendance();
  renderCoursesGrid();
  renderAssessment();
  renderTranscript();
  renderTodos();

  if (!chartsInitialized) {
    initCharts();
    chartsInitialized = true;
  }
}

function renderLedger(targetId, query = '') {
  const q = query.toLowerCase();
  const rows = LEDGER.filter(r =>
    r.desc.toLowerCase().includes(q) ||
    r.nature.toLowerCase().includes(q) ||
    r.session.toLowerCase().includes(q)
  );
  document.getElementById(targetId).innerHTML = rows.map(r => `
    <tr>
      <td class="text-muted fw-medium">${r.desc}</td>
      <td>${r.nature}</td>
      <td>${r.session}</td>
      <td>${r.date}</td>
      <td class="text-end">${r.chg.toLocaleString()}</td>
      <td class="text-end ${r.amt < 0 ? 'text-success fw-semibold' : ''}">${r.amt.toLocaleString()}</td>
      <td class="text-end fw-semibold">${r.bal.toLocaleString()}</td>
    </tr>
  `).join('');
}

function renderTimetable() {
  const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  document.getElementById('tt-visual-container').innerHTML = days.map(day => {
    const items = COURSES.filter(c => c.day === day);
    return `
      <div class="day-col">
        <h6>${day}</h6>
        ${items.length ? items.map(c => `
          <div class="class-slot ${c.type === 'Lab' ? 'lab' : (c.code === 'CSE-498' ? 'fyp' : '')}">
            <div class="fw-bold text-primary">${c.code}</div>
            <div class="fw-semibold mb-1">${c.title}</div>
            <div class="text-muted"><i class="fa-regular fa-clock me-1"></i>${c.timings}</div>
            <div class="text-muted"><i class="fa-solid fa-location-dot me-1"></i>${c.room}</div>
          </div>
        `).join('') : '<div class="small text-muted fst-italic">No scheduled classes</div>'}
      </div>
    `;
  }).join('');

  document.getElementById('timetable-full-body').innerHTML = COURSES.map(c => `
    <tr>
      <td class="fw-semibold">${c.title}</td>
      <td>${c.code}</td>
      <td class="small text-muted">${c.section}</td>
      <td>${c.room}</td>
      <td>${c.day === 'Monday' ? c.timings : ''}</td>
      <td>${c.day === 'Tuesday' ? c.timings : ''}</td>
      <td>${c.day === 'Thursday' ? c.timings : ''}</td>
      <td>${c.day === 'Friday' ? c.timings : ''}</td>
      <td>${c.day === 'Saturday' ? c.timings : ''}</td>
    </tr>
  `).join('');
}

function switchTimetableMode(mode) {
  const isVisual = mode === 'visual';
  document.getElementById('tt-visual-container').style.display = isVisual ? 'grid' : 'none';
  document.getElementById('tt-table-container').style.display = isVisual ? 'none' : 'block';
  document.getElementById('btn-tt-visual').className = isVisual ? 'btn btn-primary' : 'btn btn-outline-primary';
  document.getElementById('btn-tt-table').className = !isVisual ? 'btn btn-primary' : 'btn btn-outline-primary';
}

function renderRegistration() {
  document.getElementById('reg-courses-body').innerHTML = COURSES.map((c, idx) => `
    <tr>
      <td class="text-center">
        <input type="checkbox" class="form-check-input reg-chk" data-idx="${idx}" checked onchange="updateRegistrationSummary()" />
      </td>
      <td class="fw-semibold">${c.code}</td>
      <td>${c.title}</td>
      <td><span class="badge badge-soft-primary">${c.type}</span></td>
      <td class="fw-bold">${c.cr}</td>
      <td>A</td>
      <td>${c.instructor}</td>
      <td class="small">${c.day.slice(0, 3)} ${c.timings}</td>
      <td><span class="badge badge-soft-success">Available</span></td>
    </tr>
  `).join('');
  updateRegistrationSummary();
}

function updateRegistrationSummary() {
  let totalCr = 0;
  document.querySelectorAll('.reg-chk:checked').forEach(chk => {
    totalCr += COURSES[chk.dataset.idx].cr;
  });
  document.getElementById('reg-total-cr').textContent = totalCr;
  document.getElementById('reg-fee-est').textContent = 'PKR ' + (totalCr * 10080).toLocaleString();

  const clashAlert = document.getElementById('reg-clash-alert');
  if (totalCr > 18) {
    clashAlert.classList.remove('d-none');
    clashAlert.classList.add('d-flex');
    document.getElementById('reg-clash-text').textContent = 'Credit hour limit exceeded (Max 18 Credit Hours).';
  } else {
    clashAlert.classList.add('d-none');
    clashAlert.classList.remove('d-flex');
  }
}

function confirmRegistration() {
  const cr = document.getElementById('reg-total-cr').textContent;
  const fee = document.getElementById('reg-fee-est').textContent;
  alert(`Registration confirmed for ${cr} Credit Hours!\nVoucher #F26-8842 generated (${fee}).`);
}

/* ================= CGPA SIMULATOR ================= */
function renderSimulator() {
  document.getElementById('sim-courses-body').innerHTML = COURSES.map((c, idx) => `
    <tr>
      <td class="fw-semibold">${c.code}</td>
      <td>${c.title}</td>
      <td>${c.cr}</td>
      <td>
        <select class="form-select form-select-sm sim-grade" data-cr="${c.cr}" data-idx="${idx}" onchange="recalcCGPA()">
          ${Object.keys(GRADE_SCALE).map(g =>
            `<option value="${g}" ${g === 'B+' ? 'selected' : ''}>${g} (${GRADE_SCALE[g].toFixed(1)})</option>`
          ).join('')}
        </select>
      </td>
      <td class="fw-bold" id="sim-pts-${idx}">${(c.cr * 3.3).toFixed(2)}</td>
    </tr>
  `).join('');
  recalcCGPA();
}

function recalcCGPA() {
  let semPts = 0;
  let semCr = 0;
  document.querySelectorAll('.sim-grade').forEach(sel => {
    const cr = parseFloat(sel.dataset.cr);
    const pts = cr * GRADE_SCALE[sel.value];
    semPts += pts;
    semCr += cr;
    document.getElementById(`sim-pts-${sel.dataset.idx}`).textContent = pts.toFixed(2);
  });
  const sgpa = semCr ? semPts / semCr : 0;
  const prevCr = 94;
  const prevCGPA = 2.13;
  const newCGPA = (prevCr * prevCGPA + semPts) / (prevCr + semCr);

  document.getElementById('sim-sgpa').textContent = sgpa.toFixed(2);
  document.getElementById('sim-projected-cgpa').textContent = newCGPA.toFixed(2);
  calcTargetRequired();
}

function calcTargetRequired() {
  const goal = parseFloat(document.getElementById('target-cgpa-input').value) || 2.5;
  const reqSGPA = ((goal * (94 + 18)) - (2.13 * 94)) / 18;
  const msgEl = document.getElementById('target-cgpa-msg');

  if (reqSGPA > 4.0) {
    msgEl.innerHTML = `<span class="text-danger">Goal ${goal.toFixed(2)} requires ${reqSGPA.toFixed(2)} SGPA (exceeds 4.0; needs multiple semesters).</span>`;
  } else if (reqSGPA <= 0) {
    msgEl.innerHTML = `<span class="text-success">Target already achieved!</span>`;
  } else {
    msgEl.innerHTML = `You need a Fall 2026 SGPA of <strong>${reqSGPA.toFixed(2)}</strong> to reach <strong>${goal.toFixed(2)}</strong> CGPA.`;
  }
}

function resetSimulator() {
  document.querySelectorAll('.sim-grade').forEach(s => { s.value = 'B+'; });
  recalcCGPA();
}

/* ================= ATTENDANCE & COURSES & ASSESSMENTS ================= */
function renderAttendance() {
  document.getElementById('attendance-detail-body').innerHTML = COURSES.map(c => {
    const pct = c.attendance;
    const conducted = 20;
    const attended = Math.round((pct / 100) * conducted);
    const needed = pct < 75 ? Math.max(0, 3 * conducted - 4 * attended) : 0;

    const badge = pct >= 75
      ? '<span class="badge badge-soft-success">Eligible (&ge; 75%)</span>'
      : '<span class="badge badge-soft-danger">At Risk (&lt; 75%)</span>';

    const rec = pct >= 75
      ? '<span class="text-success small">Safe standing. Maintain regular attendance.</span>'
      : `<span class="text-danger small fw-semibold">Attend next ${needed} consecutive classes to reach 75%.</span>`;

    return `
      <tr>
        <td class="fw-semibold">${c.code}</td>
        <td>${c.title}</td>
        <td class="fw-bold">${pct}%</td>
        <td style="min-width: 130px;">
          <div class="progress" style="height: 8px;">
            <div class="progress-bar ${pct >= 75 ? 'bg-success' : 'bg-danger'}" style="width: ${pct}%"></div>
          </div>
        </td>
        <td>${badge}</td>
        <td>${rec}</td>
      </tr>
    `;
  }).join('');
}

function renderCoursesGrid() {
  document.getElementById('courses-cards-grid').innerHTML = COURSES.map(c => `
    <div class="col-md-6 col-xl-4">
      <div class="card-custom h-100 mb-0">
        <div class="card-body-custom">
          <div class="d-flex justify-content-between align-items-start mb-2">
            <span class="badge badge-soft-primary fw-semibold">${c.code}</span>
            <span class="badge ${c.attendance >= 75 ? 'badge-soft-success' : 'badge-soft-danger'}">${c.attendance}% Att.</span>
          </div>
          <h6 class="fw-bold mb-1">${c.title}</h6>
          <div class="small text-muted mb-2">${c.instructor}</div>
          <div class="small text-muted"><i class="fa-regular fa-clock me-1"></i>${c.day} ${c.timings}</div>
          <div class="small text-muted mb-3"><i class="fa-solid fa-door-open me-1"></i>${c.room}</div>
          <button class="btn btn-sm btn-outline-primary w-100" onclick="alert('Opening eLMS Topic #${c.lmsId}: Lecture slides & assignments.')">
            Open eLMS Materials
          </button>
        </div>
      </div>
    </div>
  `).join('');
}

function renderAssessment() {
  document.getElementById('assessment-body').innerHTML = COURSES.map(c => `
    <tr>
      <td class="fw-semibold">${c.code}</td>
      <td>${c.title}</td>
      <td>8.0 / 10</td>
      <td>8.5 / 10</td>
      <td>22.0 / 30</td>
      <td><span class="badge badge-soft-primary">In Progress</span></td>
    </tr>
  `).join('');
}

function renderTranscript() {
  document.getElementById('transcript-body').innerHTML = GPA_HISTORY.map(h => `
    <tr>
      <td class="fw-semibold">${h.term}</td>
      <td class="fw-bold ${h.gpa >= 2.0 ? 'text-success' : 'text-warning'}">${h.gpa.toFixed(2)}</td>
      <td>
        ${h.gpa >= 2.0
          ? '<span class="badge badge-soft-success">Good Standing</span>'
          : '<span class="badge badge-soft-warning">Academic Warning</span>'}
      </td>
    </tr>
  `).join('');
}

/* ================= TODO LIST ================= */
function renderTodos() {
  localStorage.setItem('uitu_todos', JSON.stringify(todos));
  const html = todos.map((t, i) => `
    <div class="d-flex align-items-center justify-content-between p-2 border-bottom">
      <div class="form-check">
        <input class="form-check-input" type="checkbox" ${t.done ? 'checked' : ''} onchange="toggleTodo(${i})" />
        <label class="form-check-label small ${t.done ? 'text-decoration-line-through text-muted' : 'fw-medium'}">${t.text}</label>
      </div>
      <button class="btn btn-sm text-danger" onclick="deleteTodo(${i})" aria-label="Delete task">
        <i class="fa-solid fa-trash"></i>
      </button>
    </div>
  `).join('');

  const empty = '<p class="small text-muted mb-0">No tasks pending.</p>';
  document.getElementById('dashboard-todo-preview').innerHTML = html || empty;
  document.getElementById('full-todo-list').innerHTML = html || empty;
}

function addTodo(e) {
  e.preventDefault();
  const inp = document.getElementById('new-todo-input');
  if (!inp.value.trim()) return;
  todos.unshift({ text: inp.value.trim(), done: false });
  inp.value = '';
  renderTodos();
}

function toggleTodo(i) {
  todos[i].done = !todos[i].done;
  renderTodos();
}

function deleteTodo(i) {
  todos.splice(i, 1);
  renderTodos();
}

/* ================= APEXCHARTS ================= */
function initCharts() {
  new ApexCharts(document.querySelector('#chart-gpa'), {
    chart: { type: 'area', height: 155, toolbar: { show: false } },
    series: [{ name: 'GPA', data: GPA_HISTORY.map(g => g.gpa) }],
    xaxis: { categories: GPA_HISTORY.map(g => g.term), labels: { style: { fontSize: '10px' } } },
    yaxis: { min: 0, max: 4 },
    colors: ['#3699FF'],
    stroke: { curve: 'smooth', width: 2.5 },
    dataLabels: { enabled: false }
  }).render();

  new ApexCharts(document.querySelector('#chart-attendance'), {
    chart: { type: 'bar', height: 165, toolbar: { show: false } },
    series: [{ name: 'Attendance %', data: COURSES.map(c => c.attendance) }],
    xaxis: { categories: COURSES.map(c => c.code), labels: { style: { fontSize: '9px' } } },
    yaxis: { min: 0, max: 100 },
    plotOptions: { bar: { distributed: true, borderRadius: 4 } },
    colors: COURSES.map(c => (c.attendance >= 75 ? '#1BC5BD' : '#F64E60')),
    legend: { show: false },
    dataLabels: { enabled: false }
  }).render();

  new ApexCharts(document.querySelector('#chart-degree'), {
    chart: { type: 'radialBar', height: 220 },
    series: [69],
    labels: ['Completed'],
    colors: ['#1BC5BD'],
    plotOptions: {
      radialBar: {
        hollow: { size: '62%' },
        dataLabels: {
          value: { fontSize: '24px', fontWeight: 700, formatter: val => val + '%' }
        }
      }
    }
  }).render();
}