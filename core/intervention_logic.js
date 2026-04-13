class InterventionLogic {
    constructor() {
        this.protocols = {
            DIGITAL_SOVEREIGNTY: [
                "Isolasi segera node infrastruktur yang anomali.",
                "Aktifkan audit forensik log akses data.",
                "Siapkan draf nota keberatan teknis."
            ],
            DEFAULT: ["Tingkatkan frekuensi OSINT.", "Verifikasi sumber sekunder."]
        };
    }

    getProcedures(analysis) {
        const domain = analysis.domain.toUpperCase();
        if (domain.includes('DATA') || domain.includes('KOMINFO')) {
            return this.protocols.DIGITAL_SOVEREIGNTY;
        }
        return this.protocols.DEFAULT;
    }
}

module.exports = new InterventionLogic();