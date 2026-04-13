const axios = require('axios');

// Target Operasi OSINT
const TARGET_REPO = 'Resonansi7/Resonansi7'; // Ganti username target
const CHECK_INTERVAL = 60 * 60 * 1000; // Cek setiap 1 jam
let lastWatcherCount = 0;

async function scanAnomaly() {
    try {
        console.log(`[RRA] Scanning target: ${TARGET_REPO}...`);
        const res = await axios.get(`https://api.github.com/repos/${TARGET_REPO}`);
        const currentWatchers = res.data.subscribers_count;

        if (lastWatcherCount !== 0 && currentWatchers > lastWatcherCount) {
            const spike = currentWatchers - lastWatcherCount;
            console.log(`[ALERT] Anomali terdeteksi! Lonjakan ${spike} watcher baru di ${TARGET_REPO}.`);
            // TODO: Integrasi ke WA bot buat kirim pesan ke nomor lo sendiri
        } else {
            console.log(`[RRA] Status normal. Watchers: ${currentWatchers}`);
        }
        lastWatcherCount = currentWatchers;
    } catch (e) {
        console.log('[RRA ERROR] Target tidak merespon atau limit API tercapai.');
    }
}

setInterval(scanAnomaly, CHECK_INTERVAL);
scanAnomaly(); // Eksekusi pertama