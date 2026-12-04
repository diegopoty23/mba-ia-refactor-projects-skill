function loadConfig(env = process.env) {
    const port = Number.parseInt(env.PORT || '3000', 10);

    return {
        port: Number.isInteger(port) && port > 0 ? port : 3000,
        adminApiToken: env.ADMIN_API_TOKEN || null
    };
}

module.exports = { loadConfig };
