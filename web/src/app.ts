type Severity = "low" | "medium" | "high";
type FeedbackStatus = "approved" | "rejected" | "corrected";

interface RegressionFinding {
  suite: string;
  metric: string;
  unit: string;
  baseline_value: number;
  candidate_value: number;
  delta: number;
  pct_change: number;
  degradation_pct: number;
  severity: Severity;
}

interface LogEvidence {
  line_number: number;
  timestamp: string;
  level: string;
  service: string;
  message: string;
}

interface KnownIssueMatch {
  issue_id: string;
  title: string;
  score: number;
  summary: string;
  mitigation: string;
}

interface TriageReport {
  report_id: string;
  baseline_run_id: string;
  candidate_run_id: string;
  summary: string;
  regressions: RegressionFinding[];
  evidence_logs: LogEvidence[];
  matched_issues: KnownIssueMatch[];
  confidence: number;
  recommended_actions: string[];
}

let currentReportId: string | null = null;

async function runTriage(): Promise<void> {
  const btn = document.getElementById("run-triage") as HTMLButtonElement | null;
  const summaryEl = document.getElementById("summary-text");
  const feedbackControls = document.getElementById("feedback-controls");
  const feedbackMsg = document.getElementById("feedback-msg");
  const regBody = document.getElementById("reg-body");
  const logsList = document.getElementById("logs-list");
  const issuesList = document.getElementById("issues-list");

  if (!btn || !summaryEl || !feedbackControls || !feedbackMsg || !regBody || !logsList || !issuesList) {
    return;
  }

  btn.textContent = "Running...";
  try {
    const res = await fetch("/triage", { method: "POST" });
    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`);
    }
    const data: TriageReport = await res.json();
    currentReportId = data.report_id;

    summaryEl.innerHTML = `<span class="summary">${data.summary}</span> <span class="muted">(id: ${data.report_id} · confidence: ${data.confidence})</span>`;
    feedbackControls.style.display = "flex";
    feedbackMsg.textContent = "";

    regBody.innerHTML =
      data.regressions
        .map(
          (r) => `
          <tr>
            <td><strong>${r.suite}</strong></td>
            <td><code>${r.metric}</code></td>
            <td>${r.baseline_value} ${r.unit}</td>
            <td>${r.candidate_value} ${r.unit}</td>
            <td>${r.degradation_pct.toFixed(1)}%</td>
            <td><span class="sev sev-${r.severity}">${r.severity.toUpperCase()}</span></td>
          </tr>
        `
        )
        .join("") || '<tr><td colspan="6" class="muted">No regressions above threshold.</td></tr>';

    logsList.innerHTML =
      data.evidence_logs
        .map(
          (l) =>
            `<div class="log-line"><strong>L${l.line_number} [${l.level}] [${l.service}]</strong> ${l.message}</div>`
        )
        .join("") || '<span class="muted">No WARN/ERROR logs found.</span>';

    issuesList.innerHTML =
      data.matched_issues
        .map(
          (i) => `
          <div class="log-line">
            <strong>${i.issue_id}</strong> (score ${i.score}) — ${i.title}<br/>
            <span class="muted">Mitigation: ${i.mitigation}</span>
          </div>
        `
        )
        .join("") || '<span class="muted">No known issues matched.</span>';
  } catch (err) {
    summaryEl.textContent = `Failed to run triage: ${String(err)}`;
  } finally {
    btn.textContent = "Run Triage";
  }
}

document.getElementById("run-triage")?.addEventListener("click", () => {
  void runTriage();
});

document.querySelectorAll<HTMLButtonElement>("[data-status]").forEach((btn) => {
  btn.addEventListener("click", async () => {
    if (!currentReportId) return;
    const notesInput = document.getElementById("feedback-notes") as HTMLInputElement | null;
    const feedbackMsg = document.getElementById("feedback-msg");
    const status = btn.dataset.status as FeedbackStatus | undefined;
    if (!status || !notesInput || !feedbackMsg) return;

    const res = await fetch("/feedback", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        report_id: currentReportId,
        status,
        notes: notesInput.value,
      }),
    });

    if (res.ok) {
      feedbackMsg.textContent = `Feedback saved: ${status} for ${currentReportId}.`;
      notesInput.value = "";
    }
  });
});

void runTriage();
