(function () {

    let currentAdmin = null;
    let reports = [];

    const totalCount = document.getElementById("total-count");
    const receivedCount = document.getElementById("received-count");
    const progressCount = document.getElementById("progress-count");
    const resolvedCount = document.getElementById("resolved-count");

    const reportList = document.getElementById("admin-reports-list");
    const searchInput = document.getElementById("search-reports");
    const categoryFilter = document.getElementById("filter-category");
    const priorityFilter = document.getElementById("filter-priority");
    const statusFilter = document.getElementById("filter-status");
    const message = document.getElementById("admin-message");


    // ESCAPE HTML

    function escapeHTML(value) {
        return String(value ?? "").replace(/[&<>"']/g, char => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        })[char]);
    }


    // FORMAT DEPARTMENT NAME

    function formatDepartment(value) {

        const department = String(value || "");

        return department.charAt(0).toUpperCase() +
            department.slice(1);
    }


    // API REQUEST HELPER

    async function api(url, options = {}) {

        const response = await fetch(url, {
            credentials: "same-origin",
            cache: "no-store",
            ...options
        });

        if (response.status === 401) {

            window.location.replace("/admin-login.html");

            throw new Error("Please sign in again.");
        }

        const contentType =
            response.headers.get("content-type") || "";

        if (!contentType.includes("application/json")) {

            throw new Error(
                "Unable to connect to the server."
            );
        }

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                data.error || "Something went wrong."
            );
        }

        return data;
    }


    // VERIFY ADMIN SESSION

    async function loadAdmin() {

        currentAdmin = await api("/api/admin/me");

        if (!currentAdmin.is_admin) {

            window.location.replace("/admin-login.html");
            return false;
        }

        const department = formatDepartment(
            currentAdmin.department
        );

        document.title =
            department + " Admin | CivicVoice";


        // DISPLAY ASSIGNED DEPARTMENT

        const heading = document.querySelector("h1");

        if (heading) {

            heading.textContent =
                department + " Department Dashboard";
        }


        // RESTRICT DEPARTMENT FILTER

        if (categoryFilter) {

            categoryFilter.innerHTML = `
                <option value="${escapeHTML(currentAdmin.department)}">
                    ${escapeHTML(department)}
                </option>
            `;

            categoryFilter.disabled = true;
        }

        return true;
    }


    // LOAD DEPARTMENT COMPLAINTS

    async function loadReports() {

        reportList.textContent = "Loading complaints...";

        try {

            const data = await api("/api/admin/complaints");

            if (!Array.isArray(data)) {

                throw new Error(
                    "Unable to load complaints."
                );
            }

            reports = data;

            displayReports();

        } catch (error) {

            reports = [];

            updateStatistics(reports);

            reportList.textContent = error.message;
        }
    }


    // DASHBOARD STATISTICS

    function updateStatistics(records) {

        totalCount.textContent = records.length;

        receivedCount.textContent = records.filter(
            r => r.status === "Received"
        ).length;

        progressCount.textContent = records.filter(
            r => ["In review", "In progress"].includes(r.status)
        ).length;

        resolvedCount.textContent = records.filter(
            r => r.status === "Resolved"
        ).length;
    }


    // DISPLAY AND FILTER COMPLAINTS

    function displayReports() {

        updateStatistics(reports);

        const search = searchInput.value.trim().toLowerCase();

        const priority = priorityFilter.value;

        const status = statusFilter.value.toLowerCase();

        const filtered = reports.filter(report => {

            const matchesSearch = [

                report.reference_id,
                report.title,
                report.location,
                report.description,
                report.citizen_name

            ].some(value =>
                String(value || "")
                    .toLowerCase()
                    .includes(search)
            );

            const matchesPriority =
                !priority ||
                report.priority_level === priority;

            const matchesStatus =
                !status ||
                String(report.status || "Received")
                    .toLowerCase() === status;

            return matchesSearch &&
                matchesPriority &&
                matchesStatus;
        });


        // SORT BY PRIORITY

        const priorityOrder = {
            "Critical": 1,
            "High": 2,
            "Medium": 3,
            "Low": 4
        };

        filtered.sort((a, b) => {

            const priorityA =
                priorityOrder[a.priority_level] || 5;

            const priorityB =
                priorityOrder[b.priority_level] || 5;

            return priorityA - priorityB ||
                Number(b.priority_score) -
                Number(a.priority_score);
        });


        // EMPTY STATE

        if (!filtered.length) {

            reportList.innerHTML = `
                <div class="empty-state">

                    <h2>No complaints found</h2>

                    <p>
                        No matching complaints are available
                        for your department.
                    </p>

                </div>
            `;

            return;
        }


        // COMPLAINT CARDS

        reportList.innerHTML = filtered.map(report => {

            const status = report.status || "Received";

            const department = formatDepartment(
                report.department
            );

            const date = new Date(report.created_at);

            const displayDate = Number.isNaN(date.getTime())
                ? "Date unavailable"
                : date.toLocaleDateString("en-IN");

            return `

                <article class="report-card">

                    <div class="report-top">

                        <div>

                            <h2>
                                ${escapeHTML(report.title)}
                            </h2>

                            <span class="report-id">

                                Reference:
                                ${escapeHTML(report.reference_id)}

                            </span>

                        </div>

                        <span class="status">

                            ${escapeHTML(status)}

                        </span>

                    </div>


                    <div class="report-meta">

                        <span>${escapeHTML(department)}</span>

                        <span>·</span>

                        <span>${escapeHTML(report.language)}</span>

                        <span>·</span>

                        <span>${escapeHTML(displayDate)}</span>

                    </div>


                    <p>

                        <strong>Submitted by:</strong>

                        ${escapeHTML(report.citizen_name)}

                    </p>

                    <p>

                        <strong>Location:</strong>

                        ${escapeHTML(report.location)}

                    </p>

                    <p>

                        ${escapeHTML(report.description)}

                    </p>


                    <div class="ai-results">

                        <h3>AI Analysis Results</h3>

                        <p>

                            <strong>Assigned Department:</strong>

                            ${escapeHTML(department)}

                        </p>

                        <p>

                            <strong>Priority Level:</strong>

                            ${escapeHTML(report.priority_level)}

                        </p>

                        <p>

                            <strong>Priority Score:</strong>

                            ${escapeHTML(report.priority_score)}/100

                        </p>

                        <p>

                            <strong>Priority Reasons:</strong>

                            ${
                                Array.isArray(report.priority_reasons)
                                && report.priority_reasons.length

                                ? report.priority_reasons
                                    .map(escapeHTML)
                                    .join(", ")

                                : "No priority signals detected"
                            }

                        </p>


                        ${report.emergency_flag ? `

                            <p>

                                <strong>Emergency complaint</strong>

                            </p>

                        ` : ""}


                        ${report.translated_text ? `

                            <p>

                                <strong>English Translation:</strong>

                                ${escapeHTML(report.translated_text)}

                            </p>

                        ` : ""}

                    </div>


                    <label for="status-${escapeHTML(report.id)}">

                        Update complaint status

                    </label>

                    <select
                        class="status-select"
                        id="status-${escapeHTML(report.id)}"
                        data-id="${escapeHTML(report.id)}"
                    >

                        <option value="Received"
                            ${status === "Received" ? "selected" : ""}>

                            Received

                        </option>

                        <option value="In review"
                            ${status === "In review" ? "selected" : ""}>

                            In review

                        </option>

                        <option value="In progress"
                            ${status === "In progress" ? "selected" : ""}>

                            In progress

                        </option>

                        <option value="Resolved"
                            ${status === "Resolved" ? "selected" : ""}>

                            Resolved

                        </option>

                    </select>

                </article>

            `;

        }).join("");


        // STATUS CHANGE EVENTS

        reportList.querySelectorAll(".status-select")
            .forEach(select => {

                select.addEventListener("change", async function () {

                    const complaintId = this.dataset.id;

                    const newStatus = this.value;

                    this.disabled = true;

                    try {

                        await api(
                            `/api/admin/complaints/${complaintId}/status`,
                            {
                                method: "PATCH",

                                headers: {
                                    "Content-Type": "application/json"
                                },

                                body: JSON.stringify({
                                    status: newStatus
                                })
                            }
                        );

                        message.textContent =
                            "Complaint status updated successfully.";

                        await loadReports();

                    } catch (error) {

                        message.textContent = error.message;

                        displayReports();

                    } finally {

                        this.disabled = false;

                    }
                });

            });
    }


    // ADMIN LOGOUT

    async function logout() {

        try {

            await api("/api/admin/logout", {
                method: "POST"
            });

            window.location.replace("/admin-login.html");

        } catch (error) {

            message.textContent = error.message;

        }
    }


    // INITIALIZE ADMIN DASHBOARD

    async function init() {

        try {

            const authorized = await loadAdmin();

            if (!authorized) return;

            searchInput.addEventListener(
                "input",
                displayReports
            );

            priorityFilter.addEventListener(
                "change",
                displayReports
            );

            statusFilter.addEventListener(
                "change",
                displayReports
            );

            const refreshButton =
                document.getElementById("refresh-reports");

            if (refreshButton) {

                refreshButton.addEventListener(
                    "click",
                    loadReports
                );
            }

            const logoutButton =
                document.getElementById("admin-logout");

            if (logoutButton) {

                logoutButton.addEventListener(
                    "click",
                    logout
                );
            }

            await loadReports();

        } catch (error) {

            message.textContent = error.message;

        }
    }


    if (document.readyState === "loading") {

        document.addEventListener(
            "DOMContentLoaded",
            init
        );

    } else {

        init();

    }

})();