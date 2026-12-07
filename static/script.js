let scannedVideos = [];
let selectedIndices = new Set();

async function scanChannel() {
    const target = document.getElementById('channel-target').value.trim();
    if (!target) return alert('Vui lòng nhập ID hoặc Link kênh!');

    document.getElementById('log-box').innerText = '🔍 Đang gửi yêu cầu quét kênh...';
    try {
        const res = await fetch('/scan-channel', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ target: target, count: 0 })
        });
        const data = await res.json();

        if (data.status === 'success') {
            scannedVideos = data.videos;
            selectedIndices = new Set(scannedVideos.map((_, i) => i));
            renderVideos();
        } else {
            alert(data.message);
        }
    } catch (e) {
        alert('Lỗi kết nối máy chủ!');
    }
}

function renderVideos() {
    const grid = document.getElementById('video-grid');
    grid.innerHTML = '';
    document.getElementById('scan-results').style.display = 'block';
    updateCountText();

    scannedVideos.forEach((v, idx) => {
        const card = document.createElement('div');
        card.className = 'video-card ' + (selectedIndices.has(idx) ? 'selected' : '');
        card.onclick = () => toggleSelect(idx, card);

        const coverSrc = v.cover
            ? `/proxy-img?url=${encodeURIComponent(v.cover)}`
            : '/proxy-img?placeholder=1';

        const thumbBox = document.createElement('div');
        thumbBox.className = 'thumb-box';
        thumbBox.innerHTML = `
            <img src="${coverSrc}" referrerpolicy="no-referrer" onerror="this.src='/proxy-img?placeholder=1'">
            <div class="check-badge">✓</div>
        `;

        const info = document.createElement('div');
        info.className = 'video-info';
        info.title = v.title;
        info.textContent = v.title;

        card.appendChild(thumbBox);
        card.appendChild(info);
        grid.appendChild(card);
    });
}

function toggleSelect(idx, card) {
    if (selectedIndices.has(idx)) {
        selectedIndices.delete(idx);
        card.classList.remove('selected');
    } else {
        selectedIndices.add(idx);
        card.classList.add('selected');
    }
    updateCountText();
}

function toggleSelectAll() {
    if (selectedIndices.size === scannedVideos.length) {
        selectedIndices.clear();
    } else {
        selectedIndices = new Set(scannedVideos.map((_, i) => i));
    }
    renderVideos();
}

function updateCountText() {
    document.getElementById('select-count-info').innerText =
        `Đã chọn ${selectedIndices.size} / ${scannedVideos.length} video`;
}

async function downloadSelectedVideos() {
    if (selectedIndices.size === 0) return alert('Vui lòng chọn ít nhất 1 video!');
    const selectedLinks = Array.from(selectedIndices).map(i => scannedVideos[i].url);

    const res = await fetch('/download', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ raw_text: selectedLinks.join('\n'), count: 0 })
    });
    const data = await res.json();
    if (data.status !== 'success') alert(data.message);
}

async function downloadRawLinks() {
    const text = document.getElementById('raw-links').value.trim();
    if (!text) return alert('Vui lòng dán danh sách link TikTok!');

    const res = await fetch('/download', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ raw_text: text, count: 0 })
    });
    const data = await res.json();
    if (data.status !== 'success') alert(data.message);
}

async function stopDownload() {
    await fetch('/stop', { method: 'POST' });
}

setInterval(async () => {
    try {
        const res = await fetch('/get-logs');
        const data = await res.json();
        if (data.logs) {
            const logBox = document.getElementById('log-box');
            logBox.innerText = data.logs;
            logBox.scrollTop = logBox.scrollHeight;
        }
    } catch (e) {}
}, 1000);