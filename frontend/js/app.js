(function () {

    let currentUser = null;
    const REPORT_KEY = 'civicvoice_demo_reports';

    const esc = (v) => String(v ?? '').replace(
        /[&<>"']/g,
        c => ({
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#39;'
        }[c])
    );


    // CURRENT USER

    function user() {
        return currentUser;
    }

    async function loadUser() {
        try {
            const response = await fetch('/api/me');

            currentUser = response.ok
                ? await response.json()
                : null;

        } catch {
            currentUser = null;
        }
    }


    // TEMPORARY COMPLAINT STORAGE

    function reports() {
        if (!currentUser) return [];

        try {
            const key = REPORT_KEY + '_' + currentUser.id;

            const value = JSON.parse(
                localStorage.getItem(key) || '[]'
            );

            return Array.isArray(value) ? value : [];

        } catch {
            return [];
        }
    }


    // NAVIGATION HEADER

    function header() {

        const u = user();

        const current =
            location.pathname.split('/').pop() || 'index.html';

        const items = [
            ['index.html', 'Home'],
            ['submit.html', 'Report an issue'],
            ['submissions.html', 'My reports'],
            ['about.html', 'About']
        ];

        const host = document.getElementById('site-header');

        if (!host) return;

        host.innerHTML = `
            <header class="site-header">
                <div class="nav-wrap">

                    <a class="brand" href="index.html">
                        <img class="brand-logo" src="/images/civicvoice-resolved-icon.svg" alt="CivicVoice logo">
                        <span>
                            CivicVoice
                            <small>Your voice. Your community.</small>
                        </span>
                    </a>

                    <button class="menu-toggle"
                            type="button"
                            aria-label="Open navigation"
                            aria-expanded="false">
                        ☰
                    </button>

                    <nav class="main-nav" aria-label="Main navigation">

                        ${items.map(([href, label]) => `
                            <a href="${href}"
                                ${href === current
                                    ? 'class="active" aria-current="page"'
                                    : ''}>
                                ${label}
                            </a>
                        `).join('')}

                    </nav>

                    <div class="nav-end">

                        <span class="nav-user">
                            ${u ? 'Hi, ' + esc(u.name.split(' ')[0]) : ''}
                        </span>

                        <button class="logout" type="button">
                            ${u ? 'Sign out' : 'Sign in'}
                        </button>

                        ${!u ? `
                            <a class="button primary" href="register.html">
                                Register
                            </a>
                        ` : ''}

                    </div>
                </div>
            </header>
        `;

        const toggle = host.querySelector('.menu-toggle');
        const nav = host.querySelector('.main-nav');

        toggle.addEventListener('click', () => {

            const open = nav.classList.toggle('open');

            toggle.setAttribute(
                'aria-expanded',
                String(open)
            );

            toggle.setAttribute(
                'aria-label',
                open ? 'Close navigation' : 'Open navigation'
            );
        });


        // LOGOUT

        host.querySelector('.logout').addEventListener(
            'click',
            async () => {

                if (user()) {
                    try {

                        const response = await fetch('/api/logout', {
                            method: 'POST'
                        });

                        if (!response.ok) {
                            throw new Error('Logout failed');
                        }

                        currentUser = null;

                        sessionStorage.removeItem(
                            'civicvoice_latest_id'
                        );

                    } catch (error) {
                        alert(error.message);
                        return;
                    }
                }

                location.href = 'login.html';
            }
        );
    }


    // FOOTER

    function footer() {

        const el = document.getElementById('site-footer');

        if (el) {
            el.innerHTML = `
                <footer class="site-footer">
                    <div class="footer-inner">
                        <span>© 2026 CivicVoice</span>
                        <span>
                            Your voice. Your community.
                        </span>
                    </div>
                </footer>
            `;
        }
    }


    // LOGIN

    function login() {

        const form = document.getElementById('login-form');

        if (!form) return;

        form.addEventListener('submit', async (e) => {

            e.preventDefault();

            const d = new FormData(form);
            const errorBox = document.getElementById('login-error');

            errorBox.textContent = '';

            try {

                const response = await fetch('/api/login', {
                    method: 'POST',

                    headers: {
                        'Content-Type': 'application/json'
                    },

                    body: JSON.stringify({
                        email: d.get('email'),
                        password: d.get('password')
                    })
                });

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(
                        data.error || 'Login failed'
                    );
                }

                location.href = 'index.html';

            } catch (error) {
                errorBox.textContent = error.message;
            }
        });
    }


    // REGISTRATION

    function register() {

        const form = document.getElementById('register-form');

        if (!form) return;

        form.addEventListener('submit', async (e) => {

            e.preventDefault();

            const d = new FormData(form);

            const errorBox =
                document.getElementById('register-error');

            errorBox.textContent = '';

            if (
                d.get('password') !==
                d.get('confirm-password')
            ) {
                errorBox.textContent = 'Passwords do not match';
                return;
            }

            try {

                const response = await fetch('/api/register', {

                    method: 'POST',

                    headers: {
                        'Content-Type': 'application/json'
                    },

                    body: JSON.stringify({
                        name: d.get('name'),
                        email: d.get('email'),
                        password: d.get('password')
                    })
                });

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(
                        data.error || 'Registration failed'
                    );
                }

                alert('Registration successful. Please sign in.');

                location.href = 'login.html';

            } catch (error) {
                errorBox.textContent = error.message;
            }
        });
    }


    // COMPLAINT SUBMISSION

    function submit() {

        const form = document.getElementById('complaint-form');

        if (!form) return;

        form.addEventListener('submit', async (e) => {

            e.preventDefault();

            if (!currentUser) {
                location.href = 'login.html';
                return;
            }

            if (!form.reportValidity()) return;

            const d = new FormData(form);

            const submitButton =
                form.querySelector('button[type="submit"]');

            try {

                submitButton.disabled = true;

                submitButton.textContent =
                    'Analysing complaint...';


                // SEND COMPLAINT TO AI BACKEND

                const response = await fetch('/api/analyze', {

                    method: 'POST',

                    headers: {
                        'Content-Type': 'application/json'
                    },

                    body: JSON.stringify({
                        description: String(
                            d.get('description')
                        ).trim(),

                        language: d.get('language')
                    })
                });

                if (response.status === 401) {
                    location.href = 'login.html';
                    return;
                }

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(
                        data.error || 'AI analysis failed'
                    );
                }

                const ai = data.result;

                const all = reports();

                const now = new Date();

                const id = 'CV-' +
                    now.getFullYear() + '-' +
                    Math.random()
                        .toString(36)
                        .slice(2, 8)
                        .toUpperCase();


                // SAVE COMPLAINT

                all.unshift({

                    id,

                    user_id: currentUser.id,

                    title: String(d.get('title')).trim(),

                    category: d.get('category') ||
                        ai.predicted_department,

                    language: d.get('language'),

                    location: String(
                        d.get('location')
                    ).trim(),

                    description: String(
                        d.get('description')
                    ).trim(),

                    date: now.toISOString(),

                    status: 'Received',

                    predicted_department:
                        ai.predicted_department,

                    priority_level:
                        ai.priority_level,

                    priority_score:
                        ai.priority_score,

                    priority_reasons:
                        ai.priority_reasons,

                    emergency_flag:
                        ai.emergency_flag,

                    translated_text:
                        ai.translated_text
                });


                // TEMPORARY USER-SPECIFIC BROWSER STORAGE

                localStorage.setItem(
                    REPORT_KEY + '_' + currentUser.id,
                    JSON.stringify(all)
                );

                sessionStorage.setItem(
                    'civicvoice_latest_id',
                    id
                );

                location.href = 'submissions.html';

            } catch (error) {

                alert(
                    'Could not analyse complaint: ' +
                    error.message
                );

                submitButton.disabled = false;

                submitButton.textContent =
                    'Submit report';
            }
        });
    }


    // DISPLAY USER COMPLAINTS

    function drawReports() {

        const root =
            document.getElementById('submissions-list');

        if (!root) return;

        const all = reports();

        const latest =
            sessionStorage.getItem('civicvoice_latest_id');

        if (latest) {

            const at = all.findIndex(r => r.id === latest);

            if (at >= 0) {

                const item = all.splice(at, 1)[0];

                all.unshift(item);
            }

            sessionStorage.removeItem(
                'civicvoice_latest_id'
            );
        }


        // EMPTY STATE

        if (!all.length) {

            root.innerHTML = `
                <div class="empty-state">

                    <h2>No reports yet</h2>

                    <p>
                        Your submitted complaints will appear here.
                    </p>

                    <a class="button primary" href="submit.html">
                        Create your first report →
                    </a>

                </div>
            `;

            return;
        }


        // REPORT CARDS

        root.innerHTML = all.map(r => {

            const date = new Date(r.date);

            const display = Number.isNaN(date.getTime())
                ? 'Date unavailable'
                : date.toLocaleDateString(undefined, {
                    year: 'numeric',
                    month: 'short',
                    day: 'numeric'
                });

            const aiSection = r.predicted_department
                ? `
                    <div class="ai-results">

                        <h3>AI Analysis Results</h3>

                        <p>
                            <strong>Predicted Department:</strong>
                            ${esc(r.predicted_department)}
                        </p>

                        <p>
                            <strong>Priority Level:</strong>
                            ${esc(r.priority_level)}
                        </p>

                        <p>
                            <strong>Priority Score:</strong>
                            ${esc(r.priority_score)}/100
                        </p>

                        <p>
                            <strong>Priority Reasons:</strong>

                            ${Array.isArray(r.priority_reasons)
                                && r.priority_reasons.length

                                ? r.priority_reasons
                                    .map(reason => esc(reason))
                                    .join(', ')

                                : 'No priority signals detected'}
                        </p>

                        ${r.emergency_flag
                            ? '<p><strong>Emergency:</strong> Yes</p>'
                            : ''}

                    </div>
                `
                : '';

            return `
                <article class="report-card">

                    <div class="report-top">

                        <div>

                            <h2>${esc(r.title)}</h2>

                            <span class="report-id">
                                Reference: ${esc(r.id)}
                            </span>

                        </div>

                        <span class="status ${
                            r.status === 'In review'
                                ? 'review'
                                : ''
                        }">

                            ${esc(r.status || 'Received')}

                        </span>

                    </div>

                    <div class="report-meta">

                        <span>${esc(r.category)}</span>

                        <span>·</span>

                        <span>${esc(display)}</span>

                        <span>·</span>

                        <span>${esc(r.language)}</span>

                    </div>

                    <p>
                        <strong>Location:</strong>
                        ${esc(r.location)}
                    </p>

                    <p>${esc(r.description)}</p>



                    <small>
                        Status shown is not an official government response.
                    </small>

                </article>
            `;

        }).join('');
    }


    // INITIALIZE APPLICATION

    async function init() {

        await loadUser();

        const page = location.pathname.split('/').pop();


        // PROTECT COMPLAINT PAGES

        if (
            ['submit.html', 'submissions.html'].includes(page)
            && !currentUser
        ) {
            location.href = 'login.html';
            return;
        }

        header();
        footer();
        login();
        register();
        submit();
        drawReports();

        const greeting =
            document.getElementById('welcome-user');

        if (greeting && currentUser) {

            greeting.textContent =
                'Welcome, ' +
                currentUser.name.split(' ')[0] + '!';
        }
    }


    if (document.readyState === 'loading') {

        document.addEventListener(
            'DOMContentLoaded',
            init
        );

    } else {

        init();
    }

})();