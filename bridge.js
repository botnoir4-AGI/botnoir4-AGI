const express = require('express');
const fs = require('fs-extra');
const path = require('path');
const app = express();
const PORT = 3000;

app.use(express.json());

// Path utama Umbra
const UMBRA_PATH = 'C:\\UMBRA_CORE';

// Endpoint untuk baca file
app.get('/read', async (req, res) => {
    const fileName = req.query.file;
    try {
        const data = await fs.readFile(path.join(UMBRA_PATH, fileName), 'utf8');
        res.json({ status: 'success', content: data });
    } catch (err) {
        res.status(500).json({ status: 'error', message: err.message });
    }
});

// Endpoint untuk tulis/update file (Execution Layer)
app.post('/write', async (req, res) => {
    const { fileName, content } = req.body;
    try {
        await fs.outputFile(path.join(UMBRA_PATH, fileName), content);
        res.json({ status: 'success', message: `File ${fileName} updated.` });
    } catch (err) {
        res.status(500).json({ status: 'error', message: err.message });
    }
});

app.listen(PORT, () => {
    console.log(`[UMBRA-BRIDGE] Active on http://localhost:${PORT}`);
    console.log(`[ROOTKEY] Monitoring: ${UMBRA_PATH}`);
});