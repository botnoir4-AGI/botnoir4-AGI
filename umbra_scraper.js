// UMBRA_CODE_FORGE: TC-001_STEALTH_EDITION
const puppeteer = require('puppeteer-extra');
const StealthPlugin = require('puppeteer-extra-plugin-stealth');
const fs = require('fs');

puppeteer.use(StealthPlugin());

(async () => {
    console.log("[UMBRA_LOG] Mengaktifkan Mode Siluman (Stealth)...");
    const browser = await puppeteer.launch({ 
        headless: false, // Ubah ke false agar kamu bisa melihat apa yang terjadi
        args: ['--no-sandbox'] 
    });
    
    const page = await browser.newPage();
    const targetUrl = 'https://www.indotrading.com/perusahaan/logistik-c131'; 

    try {
        console.log(`[UMBRA_LOG] Penetrasi node: ${targetUrl}`);
        await page.goto(targetUrl, { waitUntil: 'networkidle2' });

        // Tunggu 5 detik untuk memastikan konten dimuat sempurna
        await new Promise(r => setTimeout(r, 5000));

        const leadsData = await page.evaluate(() => {
            const leads = [];
            // Update selector spesifik untuk Indotrading
            const cards = document.querySelectorAll('.item-perusahaan, .box-item'); 
            
            cards.forEach(card => {
                const name = card.querySelector('.title-company, h2, h3')?.innerText.trim() || 'NULL';
                const loc = card.querySelector('.location, .city')?.innerText.trim() || 'NULL';
                
                if(name !== 'NULL') {
                    leads.push({ entity_name: name, location: loc });
                }
            });
            return leads;
        });

        if (leadsData.length > 0) {
            fs.writeFileSync('target_leads_harvest.json', JSON.stringify(leadsData, null, 2));
            console.log(`[UMBRA_LOG] Sukses! ${leadsData.length} entitas diamankan.`);
        } else {
            console.log("[UMBRA_LOG] Masih 0. Sistem mereka sangat defensif.");
        }

    } catch (e) {
        console.error("[UMBRA_ERROR]", e.message);
    } finally {
        // Jangan tutup browser dulu agar kamu bisa lihat hasilnya
        console.log("[UMBRA_LOG] Menunggu instruksi RootKey sebelum memutus koneksi...");
    }
})();