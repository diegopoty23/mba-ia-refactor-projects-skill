const express = require('express');
const Database = require('./database');
const { loadConfig } = require('./config');
const CheckoutRepository = require('./repositories/checkout.repository');
const FinancialReportRepository = require('./repositories/financial-report.repository');
const UsersRepository = require('./repositories/users.repository');
const CheckoutService = require('./services/checkout.service');
const FinancialReportService = require('./services/financial-report.service');
const UsersService = require('./services/users.service');
const createCheckoutRoutes = require('./routes/checkout.routes');
const createAdminRoutes = require('./routes/admin.routes');
const createUsersRoutes = require('./routes/users.routes');
const errorHandler = require('./middleware/error-handler');

async function createApp(options = {}) {
    const config = loadConfig();
    const databasePath = options.databasePath || ':memory:';
    const adminToken = Object.prototype.hasOwnProperty.call(options, 'adminToken')
        ? options.adminToken
        : config.adminApiToken;
    const database = new Database(databasePath);

    try {
        await database.initialize();
    } catch (error) {
        await database.close();
        throw error;
    }

    const checkoutRepository = new CheckoutRepository(database);
    const financialReportRepository = new FinancialReportRepository(database);
    const usersRepository = new UsersRepository(database);
    const checkoutService = new CheckoutService(database, checkoutRepository);
    const financialReportService = new FinancialReportService(
        database,
        financialReportRepository
    );
    const usersService = new UsersService(database, usersRepository);
    const app = express();

    app.use(express.json());
    app.use('/api/checkout', createCheckoutRoutes(checkoutService));
    app.use(
        '/api/admin',
        createAdminRoutes(financialReportService, adminToken)
    );
    app.use('/api/users', createUsersRoutes(usersService, adminToken));
    app.use(errorHandler);

    app.locals.database = database;
    app.locals.close = () => database.close();

    return app;
}

module.exports = { createApp };

if (require.main === module) {
    const { startServer } = require('./server');
    startServer().catch((error) => {
        const errorCode = /^[A-Z0-9_]+$/.test(error.code || '')
            ? error.code
            : 'STARTUP_ERROR';
        console.error('[startup] failed to start application', { code: errorCode });
        process.exitCode = 1;
    });
}
