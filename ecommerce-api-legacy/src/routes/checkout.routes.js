const express = require('express');
const createCheckoutController = require('../controllers/checkout.controller');

function createCheckoutRoutes(service) {
    const router = express.Router();
    router.post('/', createCheckoutController(service));
    return router;
}

module.exports = createCheckoutRoutes;
