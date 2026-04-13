class SocialOSINT {
    constructor() {
        this.monitoredTags = ['#BocorData', '#AntriBBM', '#ServerDown'];
    }

    async scanSocialSentiment() {
        // Simulasi deteksi sentimen negatif yang menaikkan urgensi
        return [
            {
                tag: "#BocorData",
                volume: "HIGH",
                sentiment: "NEGATIVE",
                urgency: 3.5
            }
        ];
    }
}

module.exports = new SocialOSINT();