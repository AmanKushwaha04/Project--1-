// Search input typing animation
const searchPhrases = [
  'Search transactions...',
  'Find banks...',
  'Search users...',
  'Look up transfers...'
];

const searchInput = document.getElementById('searchInput');
const searchPlaceholder = document.getElementById('searchPlaceholder');

let phraseIndex = 0;
let charIndex = 0;
let isDeleting = false;
let typingSpeed = 100;
let typingTimer = null;

function typeAnimation() {
  if (!searchPlaceholder) return;

  const currentPhrase = searchPhrases[phraseIndex];

  if (isDeleting) {
    searchPlaceholder.textContent = currentPhrase.substring(0, charIndex - 1);
    charIndex--;
    typingSpeed = 50;
  } else {
    searchPlaceholder.textContent = currentPhrase.substring(0, charIndex + 1);
    charIndex++;
    typingSpeed = 100;
  }

  if (!isDeleting && charIndex === currentPhrase.length) {
    isDeleting = true;
    typingSpeed = 2000;
  } else if (isDeleting && charIndex === 0) {
    isDeleting = false;
    phraseIndex = (phraseIndex + 1) % searchPhrases.length;
    typingSpeed = 500;
  }

  typingTimer = setTimeout(typeAnimation, typingSpeed);
}

// Start typing animation when page loads
if (searchPlaceholder) {
  typeAnimation();
}

// Handle input focus/blur
if (searchInput) {
  searchInput.addEventListener('focus', () => {
    searchPlaceholder.style.opacity = '0';
  });

  searchInput.addEventListener('blur', () => {
    if (!searchInput.value) {
      searchPlaceholder.style.opacity = '1';
    }
  });

  searchInput.addEventListener('input', () => {
    searchPlaceholder.style.opacity = searchInput.value ? '0' : '1';
  });
}

// Loader - hide after page loads
window.addEventListener('load', () => {
  const loader = document.getElementById('loader');
  if (loader) {
    loader.classList.add('hidden');
    setTimeout(() => {
      loader.style.display = 'none';
    }, 500);
  }

  // Check user authentication and display profile
  checkUserAuth();
});

// Check user authentication and update navbar
async function checkUserAuth() {
  try {
    const response = await fetch('/api/auth/me', { credentials: 'include' });

    if (!response.ok) return;

    const data = await response.json();
    if (!data.user) return;

    const user = data.user;
    const userProfile = document.getElementById('userProfile');
    const userAvatar = document.getElementById('userAvatar');
    const userName = document.getElementById('userName');
    const userIcon = document.getElementById('userIcon');

    if (userProfile && userAvatar && userName) {
      userName.textContent = user.name || user.email || 'User';

      if (user.profile_photo) {
        userAvatar.src = user.profile_photo;
      } else {
        userAvatar.src =
          'data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="%23ccc" stroke-width="2"><circle cx="12" cy="8" r="4"/><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/></svg>';
      }

      userProfile.style.display = 'flex';
      if (userIcon) userIcon.style.display = 'none';
    }
  } catch (error) {
    console.log('User not logged in');
  }
}

// Reusable page redirect helper
function goToPage(page) {
  window.location.href = page;
}

// User icon click handler
document.querySelector('.user-icon')?.addEventListener('click', () => {
  goToPage('Profile.html');
});

// User profile click handler
document.getElementById('userProfile')?.addEventListener('click', () => {
  goToPage('Profile.html');
});

// Terminal button click handler
document.getElementById('terminalBtn')?.addEventListener('click', (e) => {
  e.preventDefault();
  goToPage('terminal.html');
});

// Carousel controls
(function () {
  const track = document.getElementById('slidesTrack');
  if (!track) return;

  const total = track.querySelectorAll('.slide').length;
  let cur = 0;
  let timer = null;

  function go(n) {
    cur = (n + total) % total;
    track.style.transform = 'translateX(-' + (cur * 100) + '%)';
    resetTimer();
  }

  function resetTimer() {
    clearInterval(timer);
    timer = setInterval(() => {
      go(cur + 1);
    }, 4800);
  }

  const nextBtn = document.getElementById('nextBtn');
  const prevBtn = document.getElementById('prevBtn');

  nextBtn?.addEventListener('click', () => go(cur + 1));
  prevBtn?.addEventListener('click', () => go(cur - 1));

  resetTimer();
})();

// Bind homepage action tiles and terminal section/button links
(function bindIntegratedModules() {
  const actionItems = document.querySelectorAll('.action-grid .action-item');

  const bankTransferItem = Array.from(actionItems).find((item) =>
    item.querySelector('.action-label')?.textContent.trim() === 'Bank transfer'
  );

  if (bankTransferItem) {
    bankTransferItem.addEventListener('click', () => goToPage('bank-link.html'));
  }

  // Terminal section CTA / buttons / clickable elements
  document.querySelectorAll(
    '.terminal-section__cta, .terminal-card, #terminal-home .terminal-preview'
  ).forEach((item) => {
    item.style.cursor = 'pointer';
    item.addEventListener('click', () => goToPage('terminal.html'));
  });

  // Old optional feature/reward bindings if those sections exist
  const rewardCards = Array.from(
    document.querySelectorAll('#features .feature, .rewards .reward')
  );

  rewardCards.forEach((card) => {
    const title = (card.querySelector('h3,strong')?.textContent || '').toLowerCase();

    if (title.includes('rewards')) {
      card.addEventListener('click', () => goToPage('rewards-center.html'));
    }

    if (title.includes('scan')) {
      card.addEventListener('click', () => goToPage('qr-pay.html'));
    }

    if (title.includes('lightning')) {
      card.addEventListener('click', () => goToPage('contact-pay.html'));
    }

    if (title.includes('terminal')) {
      card.addEventListener('click', () => goToPage('terminal.html'));
    }
  });
})();




/* TRUSTLINE: REAL DASHBOARD TRANSACTION HISTORY */
function renderHomeHistory(entries) {
    const container = document.getElementById("homeTransactionList");
    if (!container) return;

    container.replaceChildren();

    const formatINR = (amount) =>
        new Intl.NumberFormat("en-IN", {
            style: "currency",
            currency: "INR",
            maximumFractionDigits: 2
        }).format(Math.abs(Number(amount) || 0));

    const recent = [...entries]
        .sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt))
        .slice(0, 5);

    if (recent.length === 0) {
        const empty = document.createElement("p");
        empty.className = "history-empty";
        empty.textContent = "No transactions found. Your recent activity will appear here.";
        container.appendChild(empty);
        return;
    }

    recent.forEach((entry) => {
        const type = String(entry.type || "transaction").toLowerCase();
        const incoming = ["deposit", "transfer_in"].includes(type);
        const outgoing = ["withdraw", "transfer_out", "contact_pay", "qr_pay"].includes(type);

        const card = document.createElement("article");
        card.className = "history-card";

        const left = document.createElement("div");
        left.className = "history-card__left";

        const icon = document.createElement("div");
        icon.className = `history-card__icon ${incoming ? "received" : outgoing ? "sent" : "bank"}`;
        icon.textContent = incoming ? "↓" : outgoing ? "↑" : "₹";
        icon.setAttribute("aria-hidden", "true");

        const details = document.createElement("div");

        const title = document.createElement("h3");
        title.className = "history-card__title";
        title.textContent = String(entry.note || type.replaceAll("_", " "));

        const meta = document.createElement("p");
        meta.className = "history-card__meta";

        const date = new Date(entry.createdAt);
        const dateText = Number.isNaN(date.getTime())
            ? "Date unavailable"
            : date.toLocaleString("en-IN");

        meta.textContent = [
            entry.bankName || "Unknown bank",
            entry.party || "",
            dateText
        ].filter(Boolean).join(" • ");

        details.append(title, meta);
        left.append(icon, details);

        const right = document.createElement("div");
        right.className = "history-card__right";

        const amount = document.createElement("div");
        amount.className = `history-card__amount ${incoming ? "positive" : outgoing ? "negative" : ""}`;
        amount.textContent = `${incoming ? "+" : outgoing ? "−" : ""} ${formatINR(entry.amount)}`;

        right.appendChild(amount);
        card.append(left, right);
        container.appendChild(card);
    });
}

/* TRUSTLINE ANALYTICS INTEGRATION */
(() => {
    const $ = (id) => document.getElementById(id);

    const formatINR = (amount) =>
        new Intl.NumberFormat("en-IN", {
            style: "currency",
            currency: "INR",
            maximumFractionDigits: 2
        }).format(amount || 0);

    const formatDate = (value) => {
        const date = new Date(value);
        if (Number.isNaN(date.getTime())) return "—";
        return date.toLocaleDateString("en-IN");
    };

    let typeChart = null;
    let bankChart = null;
    let dailyChart = null;

    function showStatus(message) {
        const status = $("analyticsStatus");
        if (status) status.textContent = message;
    }

    function renderChart(existingChart, canvasId, config) {
        const canvas = $(canvasId);
        if (!canvas || typeof Chart === "undefined") return existingChart;

        if (existingChart) existingChart.destroy();

        return new Chart(canvas, config);
    }

    function renderTable(entries) {
        const tbody = $("analyticsTransactions");
        if (!tbody) return;

        tbody.replaceChildren();

        const recent = [...entries]
            .sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt))
            .slice(0, 10);

        if (recent.length === 0) {
            const row = tbody.insertRow();
            const cell = row.insertCell();
            cell.colSpan = 4;
            cell.textContent = "No transactions found.";
            return;
        }

        recent.forEach((entry) => {
            const row = tbody.insertRow();

            [
                entry.bankName || "Unknown",
                (entry.type || "unknown").replaceAll("_", " "),
                formatINR(Math.abs(Number(entry.amount) || 0)),
                formatDate(entry.createdAt)
            ].forEach((value) => {
                const cell = row.insertCell();
                cell.textContent = value;
            });
        });
    }

    function updateAnalytics(entries) {
        const deposits = entries
            .filter((e) => e.type === "deposit")
            .reduce((sum, e) => sum + Math.abs(Number(e.amount) || 0), 0);

        const withdrawals = entries
            .filter((e) => e.type === "withdraw")
            .reduce((sum, e) => sum + Math.abs(Number(e.amount) || 0), 0);

        // Count transfer_out only to avoid double-counting internal transfers.
        const transfers = entries
            .filter((e) => e.type === "transfer_out")
            .reduce((sum, e) => sum + Math.abs(Number(e.amount) || 0), 0);

        $("analyticsDeposits").textContent = formatINR(deposits);
        $("analyticsWithdrawals").textContent = formatINR(withdrawals);
        $("analyticsTransfers").textContent = formatINR(transfers);
        $("analyticsCount").textContent = entries.length;

        const typeCounts = {};
        const bankVolumes = {};
        const dailyVolumes = {};

        entries.forEach((entry) => {
            const type = (entry.type || "unknown").replaceAll("_", " ");
            typeCounts[type] = (typeCounts[type] || 0) + 1;

            const bank = entry.bankName || "Unknown";
            bankVolumes[bank] =
                (bankVolumes[bank] || 0) + Math.abs(Number(entry.amount) || 0);

            const date = new Date(entry.createdAt);
            if (!Number.isNaN(date.getTime())) {
                const day = date.toISOString().slice(0, 10);
                dailyVolumes[day] =
                    (dailyVolumes[day] || 0) + Math.abs(Number(entry.amount) || 0);
            }
        });

        typeChart = renderChart(typeChart, "transactionTypeChart", {
            type: "doughnut",
            data: {
                labels: Object.keys(typeCounts),
                datasets: [{
                    data: Object.values(typeCounts),
                    backgroundColor: [
                        "#2563eb", "#16a34a", "#f59e0b",
                        "#dc2626", "#8b5cf6"
                    ]
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false
            }
        });

        bankChart = renderChart(bankChart, "bankVolumeChart", {
            type: "bar",
            data: {
                labels: Object.keys(bankVolumes),
                datasets: [{
                    label: "Transaction Volume (₹)",
                    data: Object.values(bankVolumes),
                    backgroundColor: "#2563eb",
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: { beginAtZero: true }
                }
            }
        });

        // Last 7 days: use local calendar dates and show zero-activity days.
        const today = new Date();
        const dailyLabels = [];
        const dailyValues = [];

        for (let offset = 6; offset >= 0; offset--) {
            const date = new Date(
                today.getFullYear(),
                today.getMonth(),
                today.getDate() - offset
            );

            const year = date.getFullYear();
            const month = String(date.getMonth() + 1).padStart(2, "0");
            const day = String(date.getDate()).padStart(2, "0");
            const key = `${year}-${month}-${day}`;

            dailyLabels.push(date.toLocaleDateString("en-IN", {
                day: "2-digit",
                month: "short"
            }));
            dailyValues.push(dailyVolumes[key] || 0);
        }

        dailyChart = renderChart(dailyChart, "dailyTransactionChart", {
            type: "line",
            data: {
                labels: dailyLabels,
                datasets: [{
                    label: "Daily Transaction Volume (₹)",
                    data: dailyValues,
                    borderColor: "#2563eb",
                    backgroundColor: "rgba(37, 99, 235, 0.12)",
                    pointBackgroundColor: "#2563eb",
                    pointRadius: 4,
                    pointHoverRadius: 6,
                    fill: true,
                    tension: 0.3
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });

        renderTable(entries);
        showStatus(`Analytics updated successfully • ${entries.length} transactions`);
    }

    async function loadAnalytics() {
        showStatus("Loading your financial analytics...");

        try {
            const response = await fetch("/api/passbook", {
                method: "GET",
                credentials: "include",
                headers: { "Accept": "application/json" }
            });

            if (response.status === 401) {
                showStatus("Please log in to view your banking analytics.");
                return;
            }

            if (!response.ok) {
                throw new Error(`Server returned ${response.status}`);
            }

            const data = await response.json();

            if (!Array.isArray(data.entries)) {
                throw new Error("Unexpected passbook response.");
            }

            updateAnalytics(data.entries);
            renderHomeHistory(data.entries);

        } catch (error) {
            console.error("TrustLine analytics error:", error);
            showStatus("Unable to load analytics. Check your server connection.");
        }
    }

    document.addEventListener("DOMContentLoaded", () => {
        if (!$("trustline-analytics")) return;

        const refreshButton = $("analyticsRefresh");
        if (refreshButton) {
            refreshButton.addEventListener("click", loadAnalytics);
        }

        loadAnalytics();
    });
})();



/* TRUSTLINE FRAUD INSIGHTS INTEGRATION */
(() => {
    const $ = (id) => document.getElementById(id);

    const formatINR = (amount) =>
        new Intl.NumberFormat("en-IN", {
            style: "currency",
            currency: "INR",
            maximumFractionDigits: 2
        }).format(Number(amount) || 0);

    // Parse CSV while supporting quoted fields.
    function parseCSV(text) {
        const rows = [];
        let row = [];
        let field = "";
        let quoted = false;

        for (let i = 0; i < text.length; i++) {
            const char = text[i];

            if (char === '"' && quoted && text[i + 1] === '"') {
                field += '"';
                i++;
            } else if (char === '"') {
                quoted = !quoted;
            } else if (char === "," && !quoted) {
                row.push(field);
                field = "";
            } else if ((char === "\n" || char === "\r") && !quoted) {
                if (char === "\r" && text[i + 1] === "\n") i++;
                row.push(field);
                if (row.some(value => value !== "")) rows.push(row);
                row = [];
                field = "";
            } else {
                field += char;
            }
        }

        row.push(field);
        if (row.some(value => value !== "")) rows.push(row);

        if (rows.length < 2) return [];

        const headers = rows[0];

        return rows.slice(1).map(values => {
            const record = {};
            headers.forEach((header, index) => {
                record[header] = values[index] ?? "";
            });
            return record;
        });
    }

    function showFraudStatus(message) {
        const status = $("fraudStatus");
        if (status) status.textContent = message;
    }

    function renderFraudTable(flagged) {
        const tbody = $("fraudTransactions");
        if (!tbody) return;

        tbody.replaceChildren();

        const topTransactions = [...flagged]
            .sort((a, b) =>
                Number(b.anomaly_score) - Number(a.anomaly_score)
            )
            .slice(0, 10);

        if (!topTransactions.length) {
            const row = tbody.insertRow();
            const cell = row.insertCell();
            cell.colSpan = 6;
            cell.textContent = "No suspicious transactions detected.";
            return;
        }

        topTransactions.forEach(transaction => {
            const row = tbody.insertRow();

            const values = [
                transaction.transaction_id,
                (transaction.transaction_type || "").replaceAll("_", " "),
                formatINR(transaction.amount),
                transaction.city,
                transaction.channel,
                Number(transaction.anomaly_score).toFixed(4)
            ];

            values.forEach(value => {
                const cell = row.insertCell();
                cell.textContent = value ?? "—";
            });
        });
    }

    async function loadFraudInsights() {
        showFraudStatus("Loading machine learning predictions...");

        try {
            const response = await fetch(
                "/analytics/reports/fraud_detection_test_results.csv",
                { cache: "no-store" }
            );

            if (!response.ok) {
                throw new Error(`CSV request failed: ${response.status}`);
            }

            const csvText = await response.text();
            const records = parseCSV(csvText);

            if (!records.length ||
                !records[0].hasOwnProperty("predicted_anomaly") ||
                !records[0].hasOwnProperty("is_anomaly")) {
                throw new Error("Unexpected prediction CSV format.");
            }

            const flagged = records.filter(
                row => Number(row.predicted_anomaly) === 1
            );

            const actualAnomalies = records.filter(
                row => Number(row.is_anomaly) === 1
            );

            const detectedAnomalies = records.filter(
                row => Number(row.is_anomaly) === 1 &&
                       Number(row.predicted_anomaly) === 1
            );

            const recall = actualAnomalies.length
                ? detectedAnomalies.length / actualAnomalies.length * 100
                : 0;

            const averageAmount = flagged.length
                ? flagged.reduce(
                    (sum, row) => sum + (Number(row.amount) || 0), 0
                  ) / flagged.length
                : 0;

            $("fraudTotal").textContent =
                records.length.toLocaleString("en-IN");

            $("fraudFlagged").textContent =
                flagged.length.toLocaleString("en-IN");

            $("fraudRecall").textContent = `${recall.toFixed(1)}%`;

            $("fraudAverage").textContent = formatINR(averageAmount);

            renderFraudTable(flagged);

            showFraudStatus(
                `Model predictions loaded successfully • ${records.length} test transactions`
            );

        } catch (error) {
            console.error("TrustLine fraud insights error:", error);
            showFraudStatus(
                "Unable to load predictions. Check the server and CSV file."
            );
        }
    }

    document.addEventListener("DOMContentLoaded", () => {
        if (!$("fraud-insights")) return;

        const refreshButton = $("fraudRefresh");

        if (refreshButton) {
            refreshButton.addEventListener("click", loadFraudInsights);
        }

        loadFraudInsights();
    });
})();




/* TRUSTLINE LIVE ACCOUNT ML INSIGHTS */
(() => {
    const $ = (id) => document.getElementById(id);

    const formatINR = (amount) =>
        new Intl.NumberFormat("en-IN", {
            style: "currency",
            currency: "INR",
            maximumFractionDigits: 2
        }).format(Number(amount) || 0);

    function setStatus(message) {
        const status = $("liveFraudStatus");
        if (status) status.textContent = message;
    }

    function renderLiveTransactions(results) {
        const tbody = $("liveFraudTransactions");
        if (!tbody) return;

        tbody.replaceChildren();

        if (!results.length) {
            const row = tbody.insertRow();
            const cell = row.insertCell();
            cell.colSpan = 6;
            cell.textContent = "No transactions available for analysis.";
            return;
        }

        results.forEach((txn) => {
            const row = tbody.insertRow();
            const date = txn.createdAt ? new Date(txn.createdAt) : null;
            const dateText = date && !Number.isNaN(date.getTime())
                ? date.toLocaleString("en-IN")
                : "—";

            const values = [
                txn.bankName || "—",
                (txn.type || "unknown").replaceAll("_", " "),
                formatINR(txn.amount),
                dateText,
                Number(txn.anomalyScore).toFixed(6),
                txn.classification || (txn.isAnomaly ? "Anomaly Flag" : "No Anomaly Flag")
            ];

            values.forEach((value) => {
                const cell = row.insertCell();
                cell.textContent = String(value);
            });
        });
    }

    async function loadLiveFraudInsights() {
        setStatus("Analysing your account transactions...");

        try {
            const response = await fetch("/api/fraud-insights", {
                method: "GET",
                credentials: "same-origin",
                cache: "no-store"
            });

            if (response.status === 401) {
                throw new Error("Please log in to view your account ML insights.");
            }
            if (!response.ok) {
                throw new Error(`API request failed: ${response.status}`);
            }

            const data = await response.json();
            if (!data.success) {
                throw new Error(data.error || "ML analysis was unsuccessful.");
            }

            const results = Array.isArray(data.results) ? data.results : [];
            const flagged = results.filter((txn) => txn.isAnomaly).length;

            $("liveFraudTotal").textContent =
                (data.totalTransactions ?? results.length).toLocaleString("en-IN");
            $("liveFraudFlagged").textContent = flagged.toLocaleString("en-IN");
            $("liveFraudNormal").textContent =
                (results.length - flagged).toLocaleString("en-IN");

            renderLiveTransactions(results);

            setStatus(
                `Live analysis completed • ${results.length} account transactions analysed`
            );
        } catch (error) {
            console.error("TrustLine live ML insights error:", error);
            setStatus(error.message || "Unable to load live ML insights.");

            const tbody = $("liveFraudTransactions");
            if (tbody) {
                tbody.replaceChildren();
                const row = tbody.insertRow();
                const cell = row.insertCell();
                cell.colSpan = 6;
                cell.textContent = "Unable to load predictions. Please check login and server status.";
            }
        }
    }

    document.addEventListener("DOMContentLoaded", () => {
        if (!$("live-fraud-insights")) return;

        const refresh = $("liveFraudRefresh");
        if (refresh) refresh.addEventListener("click", loadLiveFraudInsights);

        loadLiveFraudInsights();
    });
})();
