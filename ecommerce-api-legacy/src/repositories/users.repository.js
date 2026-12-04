class UsersRepository {
    constructor(database) {
        this.database = database;
    }

    findById(userId) {
        return this.database.get('SELECT id FROM users WHERE id = ?', [userId]);
    }

    hasEnrollments(userId) {
        return this.database.get(
            'SELECT 1 AS exists_flag FROM enrollments WHERE user_id = ? LIMIT 1',
            [userId]
        );
    }

    async deleteById(userId) {
        return this.database.run('DELETE FROM users WHERE id = ?', [userId]);
    }
}

module.exports = UsersRepository;
