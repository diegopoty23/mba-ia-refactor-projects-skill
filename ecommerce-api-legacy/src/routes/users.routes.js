const express = require('express');
const adminAuth = require('../middleware/admin-auth');
const createUsersController = require('../controllers/users.controller');

function createUsersRoutes(service, adminToken) {
    const router = express.Router();
    router.delete('/:id', adminAuth(adminToken), createUsersController(service));
    return router;
}

module.exports = createUsersRoutes;
