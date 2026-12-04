const { timingSafeEqual } = require('crypto');

function adminAuth(configuredToken) {
    return (req, res, next) => {
        if (!configuredToken) {
            res.status(503).send('Admin authentication is not configured');
            return;
        }

        const authorization = req.get('authorization') || '';
        const match = /^Bearer ([^\s]+)$/.exec(authorization);

        if (!match) {
            res.status(401).send('Unauthorized');
            return;
        }

        const supplied = Buffer.from(match[1]);
        const expected = Buffer.from(configuredToken);

        if (supplied.length !== expected.length || !timingSafeEqual(supplied, expected)) {
            res.status(401).send('Unauthorized');
            return;
        }

        next();
    };
}

module.exports = adminAuth;
