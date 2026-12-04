const sqlite3 = require('sqlite3').verbose();

class Database {
    constructor(filename = ':memory:') {
        this.connection = new sqlite3.Database(filename);
        this.queue = Promise.resolve();
    }

    run(sql, params = []) {
        return new Promise((resolve, reject) => {
            this.connection.run(sql, params, function onRun(error) {
                if (error) {
                    reject(error);
                    return;
                }

                resolve({ lastID: this.lastID, changes: this.changes });
            });
        });
    }

    get(sql, params = []) {
        return new Promise((resolve, reject) => {
            this.connection.get(sql, params, (error, row) => {
                if (error) {
                    reject(error);
                    return;
                }

                resolve(row);
            });
        });
    }

    all(sql, params = []) {
        return new Promise((resolve, reject) => {
            this.connection.all(sql, params, (error, rows) => {
                if (error) {
                    reject(error);
                    return;
                }

                resolve(rows);
            });
        });
    }

    withExclusiveOperation(operation) {
        const result = this.queue.then(() => operation());
        this.queue = result.then(() => undefined, () => undefined);
        return result;
    }

    transaction(operation) {
        return this.withExclusiveOperation(async () => {
            await this.run('BEGIN IMMEDIATE');

            try {
                const result = await operation();
                await this.run('COMMIT');
                return result;
            } catch (error) {
                try {
                    await this.run('ROLLBACK');
                } catch (rollbackError) {
                    const transactionError = new Error(
                        'Database transaction and rollback failed'
                    );
                    transactionError.transactionError = error;
                    transactionError.rollbackError = rollbackError;
                    throw transactionError;
                }

                throw error;
            }
        });
    }

    exclusive(operation) {
        return this.withExclusiveOperation(() => operation());
    }

    async initialize() {
        await this.run('PRAGMA foreign_keys = ON');
        await this.run(`
            CREATE TABLE users (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                pass TEXT
            )
        `);
        await this.run(`
            CREATE TABLE courses (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                price REAL NOT NULL,
                active INTEGER NOT NULL
            )
        `);
        await this.run(`
            CREATE TABLE enrollments (
                id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
                course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE RESTRICT
            )
        `);
        await this.run(`
            CREATE TABLE payments (
                id INTEGER PRIMARY KEY,
                enrollment_id INTEGER NOT NULL REFERENCES enrollments(id) ON DELETE RESTRICT,
                amount REAL NOT NULL,
                status TEXT NOT NULL
            )
        `);
        await this.run(`
            CREATE TABLE audit_logs (
                id INTEGER PRIMARY KEY,
                action TEXT NOT NULL,
                created_at DATETIME NOT NULL
            )
        `);

        await this.run(
            'INSERT INTO users (name, email, pass) VALUES (?, ?, NULL)',
            ['Leonan', 'leonan@fullcycle.com.br']
        );
        await this.run(
            'INSERT INTO courses (title, price, active) VALUES (?, ?, ?), (?, ?, ?)',
            ['Clean Architecture', 997.00, 1, 'Docker', 497.00, 1]
        );
        await this.run(
            'INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)',
            [1, 1]
        );
        await this.run(
            'INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)',
            [1, 997.00, 'PAID']
        );
    }

    async close() {
        await this.queue;
        return new Promise((resolve, reject) => {
            this.connection.close((error) => {
                if (error) {
                    reject(error);
                    return;
                }

                resolve();
            });
        });
    }
}

module.exports = Database;
