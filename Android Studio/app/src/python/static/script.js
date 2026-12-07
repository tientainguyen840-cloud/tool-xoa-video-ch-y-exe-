let logTimer = null;

async function startDownload() {
    const urls = document.getElementById("urlsInput").value.trim();
    if (!urls) {
        alert("Vui lòng dán ít nhất 1 link video TikTok!");
        return;
    }

    const btn = document.getElementById("downloadBtn");
    btn.disabled = true;
    document.getElementById("statusBadge").textContent = "Đang tải...";

    try {
        const res = await fetch("/download", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ urls })
        });
        const data = await res.json();
        if (data.status !== "ok") {
            alert(data.message);
            btn.disabled = false;
            document.getElementById("statusBadge").textContent = "Sẵn sàng";
            return;
        }
        startPollingLogs();
    } catch (err) {
        alert("Lỗi kết nối máy chủ nội bộ: " + err);
        btn.disabled = false;
    }
}

function startPollingLogs() {
    if (logTimer) clearInterval(logTimer);
    logTimer = setInterval(async () => {
        try {
            const res = await fetch("/logs");
            const data = await res.json();
            const logBox = document.getElementById("logBox");
            if (data.logs && data.logs.length > 0) {
                logBox.textContent = data.logs.join("\n");
                logBox.scrollTop = logBox.scrollHeight;
            }
            if (!data.is_downloading) {
                clearInterval(logTimer);
                document.getElementById("downloadBtn").disabled = false;
                document.getElementById("statusBadge").textContent = "Hoàn tất";
            }
        } catch (_) {}
    }, 800);
}

async function saveFolder() {
    const folder = document.getElementById("folderInput").value.trim();
    const res = await fetch("/set-folder", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ folder })
    });
    const data = await res.json();
    if (data.status === "ok") {
        alert("Đã lưu thư mục: " + data.folder);
    } else {
        alert(data.message);
    }
}

async function openFolder() {
    const res = await fetch("/open-folder", { method: "POST" });
    const data = await res.json();
    if (data.status !== "ok") {
        alert(data.message);
    }
}

function clearInput() {
    document.getElementById("urlsInput").value = "";
}