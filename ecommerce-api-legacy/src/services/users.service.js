const HttpError = require('../errors/http-error');

const LEGACY_DELETE_MESSAGE = 'Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco.';

class UsersService {
    constructor(database, repository) {
        this.database = database;
        this.repository = repository;
    }

    async deleteUser(userId) {
        return this.database.transaction(async () => {
            let user;
            let hasEnrollments;

            try {
                user = await this.repository.findById(userId);
                if (!user) {
                    throw new HttpError(404, 'Usuário não encontrado', 'USER_NOT_FOUND');
                }

                hasEnrollments = await this.repository.hasEnrollments(userId);
            } catch (error) {
                if (error instanceof HttpError) {
                    throw error;
                }

                throw new HttpError(500, 'Erro DB', 'DATABASE_ERROR');
            }

            if (hasEnrollments) {
                throw new HttpError(
                    409,
                    'Usuário possui matrículas e não pode ser deletado',
                    'USER_HAS_ENROLLMENTS'
                );
            }

            let result;
            try {
                result = await this.repository.deleteById(userId);
            } catch {
                throw new HttpError(500, 'Erro DB', 'DATABASE_ERROR');
            }

            if (result.changes !== 1) {
                throw new HttpError(404, 'Usuário não encontrado', 'USER_NOT_FOUND');
            }

            return LEGACY_DELETE_MESSAGE;
        });
    }
}

module.exports = UsersService;
