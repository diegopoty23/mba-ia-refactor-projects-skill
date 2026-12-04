class CheckoutRepository {
    constructor(database) {
        this.database = database;
    }

    findActiveCourse(courseId) {
        return this.database.get(
            'SELECT id, title, price FROM courses WHERE id = ? AND active = 1',
            [courseId]
        );
    }

    findUserByEmail(email) {
        return this.database.get(
            'SELECT id, name, email FROM users WHERE email = ?',
            [email]
        );
    }

    async createUser(user) {
        const result = await this.database.run(
            'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)',
            [user.name, user.email, user.passwordHash]
        );

        return { id: result.lastID, name: user.name, email: user.email };
    }

    createEnrollment(userId, courseId) {
        return this.database.run(
            'INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)',
            [userId, courseId]
        );
    }

    createPayment(enrollmentId, amount, status) {
        return this.database.run(
            'INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)',
            [enrollmentId, amount, status]
        );
    }

    createAuditLog(action) {
        return this.database.run(
            "INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))",
            [action]
        );
    }
}

module.exports = CheckoutRepository;
