const chat = document.getElementById("chat");
const form = document.getElementById("form");
const promptEl = document.getElementById("prompt");
const sendBtn = document.getElementById("send");
const clearBtn = document.getElementById("clear");
const diagramBtn = document.getElementById("diagram");

const diagramModal = document.getElementById("diagram-modal");
const diagramContent = document.getElementById("diagram-content");
const closeDiagramBtn = document.getElementById("close-diagram");
const copyMermaidBtn = document.getElementById("copy-mermaid");

let lastMermaidSource = "";
let diagramRenderCounter = 0;

if (window.mermaid) {
    window.mermaid.initialize({
        startOnLoad: false,
        theme: "dark",
        securityLevel: "loose",
    });
}

function formatTime(date = new Date()) {
    return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function formatDuration(durationNs) {
    if (durationNs === undefined || durationNs === null || durationNs === "")
        return null;
    const num = Number(durationNs);
    if (Number.isNaN(num)) return String(durationNs);
    const seconds = num / 1e9;
    return `${seconds.toFixed(2)}s`;
}

function formatTokens(tokensUsed) {
    if (tokensUsed === undefined || tokensUsed === null || tokensUsed === "")
        return null;
    if (typeof tokensUsed === "number") {
        return `${tokensUsed.toLocaleString()} tokens`;
    }
    return `${tokensUsed} tokens`;
}

function autoResize() {
    promptEl.style.height = "auto";
    promptEl.style.height = `${Math.min(promptEl.scrollHeight, 140)}px`;
}

function setFooter(footerEl, { timestamp, duration, tokensUsed }) {
    const parts = [];
    if (timestamp) parts.push(timestamp);
    const dur = formatDuration(duration);
    if (dur) parts.push(`Duration: ${dur}`);
    const tok = formatTokens(tokensUsed);
    if (tok) parts.push(`Tokens: ${tok}`);
    footerEl.textContent = parts.join(" · ");
}

function appendMessage(
    text,
    role = "assistant",
    { loading = false, timestamp = formatTime() } = {},
) {
    const row = document.createElement("div");
    row.className = `msg-row ${role}`;

    const div = document.createElement("div");
    div.className = "msg";

    const body = document.createElement("div");
    body.className = "msg-body";

    if (loading) {
        body.classList.remove("msg-body");
        body.className = "loader";
        body.setAttribute("aria-label", "Loading response");
        body.innerHTML = "<span></span><span></span><span></span>";
    } else {
        body.textContent = text;
    }

    div.append(body);

    const footer = document.createElement("div");
    footer.className = "msg-footer";
    if (role === "user") {
        setFooter(footer, { timestamp });
    }

    row.append(div, footer);
    chat.appendChild(row);
    chat.scrollTop = chat.scrollHeight;
    return { row, div, body, footer };
}

function extractMermaid(data) {
    const raw =
        data?.diagram ??
        data?.mermaid ??
        data?.sequence ??
        data?.code ??
        data?.reply ??
        "";
    if (typeof raw !== "string") return "";
    // Strip markdown code fences if the backend returns ```mermaid ... ```
    return raw
        .trim()
        .replace(/^```(?:mermaid)?\s*\n?/i, "")
        .replace(/\n?```\s*$/i, "")
        .trim();
}

function openDiagramModal() {
    diagramModal.hidden = false;
    closeDiagramBtn.focus();
}

function closeDiagramModal() {
    diagramModal.hidden = true;
    promptEl.focus();
}

async function renderDiagramInModal(mermaidSource) {
    lastMermaidSource = mermaidSource;
    copyMermaidBtn.disabled = !mermaidSource;
    diagramContent.innerHTML = "";

    if (!mermaidSource) {
        const err = document.createElement("div");
        err.className = "diagram-error";
        err.textContent = "No Mermaid diagram was returned by /v1/diagram.";
        diagramContent.appendChild(err);
        return;
    }

    if (window.mermaid) {
        try {
            const id = `mermaid-seq-${++diagramRenderCounter}`;
            const { svg } = await window.mermaid.render(id, mermaidSource);
            const container = document.createElement("div");
            container.className = "mermaid-svg";
            container.innerHTML = svg;
            diagramContent.appendChild(container);
            return;
        } catch (err) {
            const notice = document.createElement("div");
            notice.className = "diagram-error";
            notice.textContent = `Mermaid render failed (${err.message}). Showing raw source:`;
            diagramContent.appendChild(notice);
        }
    }

    const pre = document.createElement("pre");
    pre.className = "mermaid-raw";
    pre.textContent = mermaidSource;
    diagramContent.appendChild(pre);
}

diagramBtn.addEventListener("click", async () => {
    diagramBtn.disabled = true;
    lastMermaidSource = "";
    copyMermaidBtn.disabled = true;
    diagramContent.innerHTML =
        '<div class="loader" aria-label="Generating diagram"><span></span><span></span><span></span></div>';
    openDiagramModal();

    try {
        const res = await fetch("/v1/diagram", {
            method: "GET",
            headers: { Accept: "text/plain, application/json" },
        });

        const rawText = await res.text();
        let parsed = null;
        try {
            parsed = JSON.parse(rawText);
        } catch (_) {}

        if (!res.ok) {
            const detail =
                (parsed && typeof parsed === "object" && parsed.detail) ||
                rawText.trim() ||
                `HTTP ${res.status}`;
            throw new Error(detail);
        }

        const source = parsed
            ? extractMermaid(parsed)
            : extractMermaid({ diagram: rawText });

        await renderDiagramInModal(source);
    } catch (err) {
        diagramContent.innerHTML = "";
        const errEl = document.createElement("div");
        errEl.className = "diagram-error";
        errEl.textContent = `Failed to load diagram: ${err.message}`;
        diagramContent.appendChild(errEl);
    } finally {
        diagramBtn.disabled = false;
    }
});

copyMermaidBtn.addEventListener("click", async () => {
    if (!lastMermaidSource) return;
    try {
        await navigator.clipboard.writeText(lastMermaidSource);
        const prev = copyMermaidBtn.textContent;
        copyMermaidBtn.textContent = "Copied";
        setTimeout(() => {
            copyMermaidBtn.textContent = prev;
        }, 1200);
    } catch (_) {}
});

closeDiagramBtn.addEventListener("click", closeDiagramModal);

diagramModal.addEventListener("click", (e) => {
    if (e.target.hasAttribute("data-close-modal")) {
        closeDiagramModal();
    }
});

document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !diagramModal.hidden) {
        closeDiagramModal();
    }
});

clearBtn.addEventListener("click", async () => {
    clearBtn.disabled = true;
    try {
        const res = await fetch("/v1/conversation/clear", {
            method: "DELETE",
        });
        if (!res.ok) {
            let detail = `HTTP ${res.status}`;
            try {
                const data = await res.json();
                detail = data.detail || detail;
            } catch (_) {}
            throw new Error(detail);
        }
        chat.innerHTML = "";
    } catch (err) {
        const errMsg = appendMessage(
            `Failed to clear conversation: ${err.message}`,
            "error",
        );
        setFooter(errMsg.footer, { timestamp: formatTime() });
    } finally {
        clearBtn.disabled = false;
        promptEl.focus();
    }
});

promptEl.addEventListener("input", autoResize);

promptEl.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        form.requestSubmit();
    }
});

form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const prompt = promptEl.value.trim();
    if (!prompt) return;

    const sentAt = formatTime();
    appendMessage(prompt, "user", { timestamp: sentAt });
    promptEl.value = "";
    autoResize();
    sendBtn.disabled = true;

    const pending = appendMessage("", "assistant", { loading: true });

    try {
        const res = await fetch("/v1/ask", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ prompt }),
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);

        const completedAt = formatTime();
        pending.body.className = "msg-body";
        pending.body.removeAttribute("aria-label");
        pending.body.textContent = data.reply || "(empty response)";

        setFooter(pending.footer, {
            timestamp: completedAt,
            duration: data.duration,
            tokensUsed: data.tokens_used,
        });
    } catch (err) {
        const failedAt = formatTime();
        pending.body.className = "msg-body";
        pending.body.removeAttribute("aria-label");
        pending.body.textContent = `Error: ${err.message}`;
        pending.row.classList.add("error");
        setFooter(pending.footer, { timestamp: failedAt });
    } finally {
        sendBtn.disabled = false;
        promptEl.focus();
        chat.scrollTop = chat.scrollHeight;
    }
});
