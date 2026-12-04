const { loadConfig } = require('./config');
const { createApp } = require('./app');

async function startServer() {
    const config = loadConfig();
    const app = await createApp({ adminToken: config.adminApiToken });
    const server = app.listen(config.port);

    try {
        await new Promise((resolve, reject) => {
            server.once('listening', resolve);
            server.once('error', reject);
        });
    } catch (error) {
        await app.locals.close();
        throw error;
    }

    console.log(`Ecommerce API listening on port ${config.port}`);
    return { app, server };
}

module.exports = { startServer };
