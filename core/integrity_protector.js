/**
 * Resonansi7 - Integrity Protector
 * Purpose: Detecting unauthorized modifications in core logic files.
 * Architect: Adiguna Sopyan, MPP
 */

const fs = require('fs');
const crypto = require('crypto');
const path = require('path');

class IntegrityProtector {
    constructor() {
        this.coreFiles = [
            'main.js',
            'core/satori_engine.js',
            'core/causal_nexus.js',
            'core/blindspot_mapper.js'
        ];
        this.checksumFile = path.join(__dirname, '../data/integrity_manifest.json');
    }

    /**
     * Menghasilkan hash SHA-256 untuk file.
     */
    generateHash(filePath) {
        const fileBuffer = fs.readFileSync(path.join(__dirname, '../', filePath));
        return crypto.createHash('sha256').update(fileBuffer).digest('hex');
    }

    /**
     * Mengunci state saat ini sebagai 'Gold Standard'.
     */
    lockState() {
        const manifest = {};
        this.coreFiles.forEach(file => {
            manifest[file] = this.generateHash(file);
        });
        fs.writeFileSync(this.checksumFile, JSON.stringify(manifest, null, 2));
        console.log("[INTEGRITY] All core files locked. Snapshot saved.");
    }

    /**
     * Memeriksa apakah ada file yang dimodifikasi tanpa izin.
     */
    verifyIntegrity() {
        if (!fs.existsSync(this.checksumFile)) return true;

        const manifest = JSON.parse(fs.readFileSync(this.checksumFile));
        let isCorrupted = false;

        this.coreFiles.forEach(file => {
            const currentHash = this.generateHash(file);
            if (currentHash !== manifest[file]) {
                console.error(`[CRITICAL] INTEGRITY BREACH DETECTED: ${file} has been modified!`);
                isCorrupted = true;
            }
        });

        return !isCorrupted;
    }
}

module.exports = new IntegrityProtector();