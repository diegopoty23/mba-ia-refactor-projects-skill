const HttpError = require('../errors/http-error');
const User = require('../models/user');
const { PaymentStatus, determinePaymentStatus } = require('../models/payment');

class CheckoutService {
    constructor(database, repository) {
        this.database = database;
        this.repository = repository;
    }

    async checkout(data) {
        const { usr: name, eml: email, pwd: password, c_id: courseId, card } = data || {};

        if (!name || !email || !courseId || !card || typeof card !== 'string') {
            throw new HttpError(400, 'Bad Request', 'INVALID_CHECKOUT');
        }

        return this.database.transaction(async () => {
            let course;
            let user;

            try {
                course = await this.repository.findActiveCourse(courseId);
            } catch {
                throw new HttpError(500, 'Erro DB', 'DATABASE_ERROR');
            }

            if (!course) {
                throw new HttpError(404, 'Curso não encontrado', 'COURSE_NOT_FOUND');
            }

            try {
                user = await this.repository.findUserByEmail(email);
            } catch {
                throw new HttpError(500, 'Erro DB', 'DATABASE_ERROR');
            }

            const paymentStatus = determinePaymentStatus(card);
            if (paymentStatus === PaymentStatus.DENIED) {
                throw new HttpError(400, 'Pagamento recusado', 'PAYMENT_DENIED');
            }

            if (!user) {
                if (typeof password !== 'string' || password.length === 0) {
                    throw new HttpError(400, 'Bad Request', 'PASSWORD_REQUIRED');
                }

                try {
                    const newUser = await User.register({ name, email, password });
                    user = await this.repository.createUser(newUser);
                } catch {
                    throw new HttpError(500, 'Erro ao criar usuário', 'USER_CREATE_FAILED');
                }
            }

            let enrollment;
            try {
                enrollment = await this.repository.createEnrollment(user.id, courseId);
            } catch {
                throw new HttpError(500, 'Erro Matrícula', 'ENROLLMENT_CREATE_FAILED');
            }

            try {
                await this.repository.createPayment(enrollment.lastID, course.price, paymentStatus);
            } catch {
                throw new HttpError(500, 'Erro Pagamento', 'PAYMENT_CREATE_FAILED');
            }

            try {
                await this.repository.createAuditLog(`Checkout curso ${courseId} por ${user.id}`);
            } catch {
                throw new HttpError(500, 'Erro DB', 'AUDIT_LOG_CREATE_FAILED');
            }

            return { msg: 'Sucesso', enrollment_id: enrollment.lastID };
        });
    }
}

module.exports = CheckoutService;
