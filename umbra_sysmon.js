const os = require('os');

const CRITICAL_MEMORY_THRESHOLD = 15; // Persentase sisa RAM minimal (15%)
const CHECK_INTERVAL = 10 * 1000; // Cek setiap 10 detik

setInterval(() => {
    const totalMem = os.totalmem();
    const freeMem = os.freemem();
    const freeMemPercent = (freeMem / totalMem) * 100;

    if (freeMemPercent < CRITICAL_MEMORY_THRESHOLD) {
        console.log(`[WARNING] MEMORY KRITIS: Sisa RAM hanya ${freeMemPercent.toFixed(2)}%!`);
        console.log(`[ACTION] Menginisiasi protokol pembersihan cache...`);
        // TODO: Eksekusi script shell untuk flush memory atau kill Chrome zombie
    }
}, CHECK_INTERVAL);