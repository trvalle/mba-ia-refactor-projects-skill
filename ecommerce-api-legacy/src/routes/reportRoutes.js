const express = require('express');
const router = express.Router();
const ReportController = require('../controllers/ReportController');

router.get('/financial-report', async (req, res, next) => {
    try {
        const report = await ReportController.getFinancialReport();
        res.status(200).json(report);
    } catch (err) {
        next(err);
    }
});

module.exports = router;
