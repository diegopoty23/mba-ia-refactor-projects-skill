const HttpError = require('../errors/http-error');

function createUsersController(service) {
    return async (req, res, next) => {
        const userId = Number(req.params.id);
        if (!Number.isSafeInteger(userId) || userId <= 0) {
            next(new HttpError(400, 'Bad Request', 'INVALID_USER_ID'));
            return;
        }

        try {
            const message = await service.deleteUser(userId);
            res.status(200).send(message);
        } catch (error) {
            next(error);
        }
    };
}

module.exports = createUsersController;
