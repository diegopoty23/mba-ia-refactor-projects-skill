const express = require('express');
const adminAuth = require('../middleware/admin-auth');
const createFinancialReportController = require('../controllers/financial-report.controller');

function createAdminRoutes(service, adminToken) {
    const router = express.Router();
    router.get(
        '/financial-report',
        adminAuth(adminToken),
        createFinancialReportController(service)
    );
    return router;
}

module.exports = createAdminRoutes;
