(function () {

    let currentUser = null;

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


    // API REQUEST HELPER

    async function api(url, options = {}) {

        const response = await fetch(url, {
            credentials: 'same-origin',
            ...options
        });

        const contentType =
            response.headers.get('content-type') || '';

        if (!contentType.includes('application/json')) {
            throw new Error(
                'Unable to connect to the server. Please try again.'
            );
        }

        const data = await response.json();

        if (!response.ok) {

            const error = new Error(
                data.error || 'Something went wrong. Please try again.'
            );

            error.status = response.status;

            throw error;
        }

        return data;
    }


    // CURRENT USER

    function user() {
        return currentUser;
    }

    async function loadUser() {

        try {

            currentUser = await api('/api/me');

        } catch {

            currentUser = null;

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

                        <img class="brand-logo"
                             src="/images/civicvoice-resolved-icon.svg"
                             alt="CivicVoice logo">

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
                            <a class="button primary"
                               href="register.html">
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

                if (currentUser) {

                    try {

                        await api('/api/logout', {
                            method: 'POST'
                        });

                        currentUser = null;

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

        if (!el) return;

        el.innerHTML = `
            <footer class="site-footer">

                <div class="footer-inner">

                    <span>© 2026 CivicVoice</span>

                    <span>Your voice. Your community.</span>

                </div>

            </footer>
        `;
    }


    // CITIZEN LOGIN

    function login() {

        const form = document.getElementById('login-form');

        if (!form) return;

        form.addEventListener('submit', async (e) => {

            e.preventDefault();

            const d = new FormData(form);

            const errorBox =
                document.getElementById('login-error');

            const button =
                form.querySelector('button[type="submit"]');

            errorBox.textContent = '';

            button.disabled = true;
            button.textContent = 'Signing in...';

            try {

                await api('/api/login', {

                    method: 'POST',

                    headers: {
                        'Content-Type': 'application/json'
                    },

                    body: JSON.stringify({
                        email: d.get('email'),
                        password: d.get('password')
                    })

                });

                location.href = 'index.html';

            } catch (error) {

                errorBox.textContent = error.message;

            } finally {

                button.disabled = false;
                button.textContent = 'Sign in';

            }
        });
    }


    // CITIZEN REGISTRATION

    function register() {

        const form = document.getElementById('register-form');

        if (!form) return;

        form.addEventListener('submit', async (e) => {

            e.preventDefault();

            const d = new FormData(form);

            const errorBox =
                document.getElementById('register-error');

            const button =
                form.querySelector('button[type="submit"]');

            errorBox.textContent = '';

            if (
                d.get('password') !==
                d.get('confirm-password')
            ) {

                errorBox.textContent =
                    'Passwords do not match. Please try again.';

                return;
            }

            button.disabled = true;
            button.textContent = 'Creating your account...';

            try {

                await api('/api/register', {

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

                alert(
                    'Your account has been created successfully. ' +
                    'You can now sign in.'
                );

                location.href = 'login.html';

            } catch (error) {

                errorBox.textContent = error.message;

            } finally {

                button.disabled = false;
                button.textContent = 'Create account';

            }
        });
    }


    // COMPLAINT SUBMISSION

    function submit() {

        const form =
            document.getElementById('complaint-form');

        if (!form) return;

        form.addEventListener('submit', async (e) => {

            e.preventDefault();

            if (!currentUser) {

                location.href = 'login.html';
                return;

            }

            if (!form.reportValidity()) return;

            const d = new FormData(form);

            const button =
                form.querySelector('button[type="submit"]');

            button.disabled = true;

            button.textContent =
                'Submitting your complaint...';

            try {

                const data = await api('/api/complaints', {

                    method: 'POST',

                    headers: {
                        'Content-Type': 'application/json'
                    },

                    body: JSON.stringify({

                        title: d.get('title'),

                        description: d.get('description'),

                        location: d.get('location'),

                        language: d.get('language')

                    })

                });

                alert(
                    'Your complaint has been submitted successfully!\n\n' +
                    'Reference number: ' +
                    data.reference_id
                );

                location.href = 'submissions.html';

            } catch (error) {

                if (error.status === 401) {

                    location.href = 'login.html';
                    return;

                }

                alert(error.message);

            } finally {

                button.disabled = false;

                button.textContent = 'Submit report';

            }
        });
    }


    // FORMAT DEPARTMENT NAME

    function formatDepartment(value) {

        const department = String(value || '');

        return department.charAt(0).toUpperCase() +
            department.slice(1);
    }


    // DISPLAY CITIZEN COMPLAINTS

    async function drawReports() {

        const root =
            document.getElementById('submissions-list');

        if (!root) return;

        root.textContent = 'Loading your complaints...';

        try {

            const all = await api('/api/complaints/my');

            if (!Array.isArray(all)) {

                throw new Error(
                    'Unable to load your complaints.'
                );

            }


            // EMPTY STATE

            if (!all.length) {

                root.innerHTML = `
                    <div class="empty-state">

                        <h2>No complaints yet</h2>

                        <p>
                            Your submitted complaints
                            will appear here.
                        </p>

                        <a class="button primary"
                           href="submit.html">

                            Submit your first complaint →

                        </a>

                    </div>
                `;

                return;
            }


            // DISPLAY COMPLAINT CARDS

            root.innerHTML = all.map(r => {

                const date = new Date(r.created_at);

                const display = Number.isNaN(date.getTime())
                    ? 'Date unavailable'
                    : date.toLocaleDateString('en-IN', {

                        year: 'numeric',
                        month: 'short',
                        day: 'numeric'

                    });

                const department =
                    formatDepartment(r.department);

                const statusClass = {

                    'Received': 'received',
                    'In review': 'review',
                    'In progress': 'progress',
                    'Resolved': 'resolved'

                }[r.status] || 'received';


                return `

                    <article class="report-card">

                        <div class="report-top">

                            <div>

                                <h2>${esc(r.title)}</h2>

                                <span class="report-id">

                                    Reference:
                                    ${esc(r.reference_id)}

                                </span>

                            </div>

                            <span class="status ${statusClass}">

                                ${esc(r.status || 'Received')}

                            </span>

                        </div>


                        <div class="report-meta">

                            <span>${esc(department)}</span>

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


                        <div class="ai-results">

                            <h3>AI Analysis Results</h3>

                            <p>

                                <strong>
                                    Assigned Department:
                                </strong>

                                ${esc(department)}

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
                                        .map(esc)
                                        .join(', ')

                                    : 'No priority signals detected'}

                            </p>


                            ${r.emergency_flag ? `

                                <p>

                                    <strong>
                                        Emergency complaint
                                    </strong>

                                </p>

                            ` : ''}

                        </div>

                    </article>

                `;

            }).join('');

        } catch (error) {

            if (error.status === 401) {

                location.href = 'login.html';
                return;

            }

            root.textContent = error.message;

        }
    }


    // INITIALIZE APPLICATION

    async function init() {

        await loadUser();

        const page =
            location.pathname.split('/').pop();


        // PROTECT CITIZEN PAGES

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

        await drawReports();


        // PERSONALIZED GREETING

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