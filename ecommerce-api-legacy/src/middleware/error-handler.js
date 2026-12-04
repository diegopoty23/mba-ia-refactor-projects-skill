function errorHandler(error, _req, res, next) {
    if (res.headersSent) {
        next(error);
        return;
    }

    if (error.type === 'entity.parse.failed') {
        res.status(400).send('Bad Request');
        return;
    }

    if (Number.isInteger(error.statusCode)) {
        if (error.statusCode >= 500) {
            const errorCode = /^[A-Z0-9_]+$/.test(error.code || '')
                ? error.code
                : 'REQUEST_FAILURE';
            console.error('[api] request failed', { code: errorCode });
        }

        res.status(error.statusCode).send(error.message);
        return;
    }

    const errorCode = /^[A-Z0-9_]+$/.test(error.code || '')
        ? error.code
        : 'INTERNAL_ERROR';
    console.error('[api] request failed', { code: errorCode });
    res.status(500).send('Erro interno');
}

module.exports = errorHandler;
