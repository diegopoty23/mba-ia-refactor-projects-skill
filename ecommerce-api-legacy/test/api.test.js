const assert = require('node:assert/strict');
const { once } = require('node:events');
const test = require('node:test');
const { createApp } = require('../src/app');

const ADMIN_TOKEN = 'test-admin-token';

async function startTestServer(t, options = {}) {
    const app = await createApp(options);
    const server = app.listen(0, '127.0.0.1');
    await once(server, 'listening');

    t.after(async () => {
        await new Promise((resolve, reject) => {
            server.close((error) => {
                if (error) {
                    reject(error);
                    return;
                }

                resolve();
            });
        });
        await app.locals.close();
    });

    return {
        app,
        baseUrl: `http://127.0.0.1:${server.address().port}`
    };
}

async function request(baseUrl, path, options = {}) {
    const response = await fetch(`${baseUrl}${path}`, options);
    const body = await response.text();
    let json;

    try {
        json = JSON.parse(body);
    } catch {
        json = undefined;
    }

    return { status: response.status, body, json };
}

function adminHeaders() {
    return { Authorization: `Bearer ${ADMIN_TOKEN}` };
}

test('admin endpoints require configured bearer token and reject missing credentials', async (t) => {
    const { baseUrl } = await startTestServer(t, { adminToken: null });

    const report = await request(baseUrl, '/api/admin/financial-report');
    const deletion = await request(baseUrl, '/api/users/1', { method: 'DELETE' });

    assert.equal(report.status, 503);
    assert.equal(deletion.status, 503);

    const configured = await startTestServer(t, { adminToken: ADMIN_TOKEN });
    const denied = await request(
        configured.baseUrl,
        '/api/admin/financial-report',
        { headers: { Authorization: 'Bearer invalid-token' } }
    );

    assert.equal(denied.status, 401);
});

test('financial report preserves its response shape and aggregates seeded data', async (t) => {
    const { baseUrl } = await startTestServer(t, { adminToken: ADMIN_TOKEN });

    const denied = await request(baseUrl, '/api/admin/financial-report');
    const result = await request(baseUrl, '/api/admin/financial-report', {
        headers: adminHeaders()
    });

    assert.equal(denied.status, 401);
    assert.equal(result.status, 200);
    assert.deepEqual(result.json, [
        {
            course: 'Clean Architecture',
            revenue: 997,
            students: [{ student: 'Leonan', paid: 997 }]
        },
        {
            course: 'Docker',
            revenue: 0,
            students: []
        }
    ]);
});

test('checkout preserves success payload and does not log card data or the admin token', async (t) => {
    const { app, baseUrl } = await startTestServer(t, { adminToken: ADMIN_TOKEN });
    const output = [];
    const originalLog = console.log;
    const originalError = console.error;
    console.log = (...values) => output.push(values.join(' '));
    console.error = (...values) => output.push(values.join(' '));

    let result;
    try {
        result = await request(baseUrl, '/api/checkout', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                usr: 'Guilherme',
                eml: 'gui@fullcycle.com.br',
                pwd: 'senhaforte',
                c_id: 2,
                card: '4111222233334444'
            })
        });
    } finally {
        console.log = originalLog;
        console.error = originalError;
    }

    assert.equal(result.status, 200);
    assert.deepEqual(result.json, { msg: 'Sucesso', enrollment_id: 2 });
    assert.equal(output.join('\n').includes('4111222233334444'), false);
    assert.equal(output.join('\n').includes(ADMIN_TOKEN), false);

    const user = await app.locals.database.get(
        'SELECT pass FROM users WHERE email = ?',
        ['gui@fullcycle.com.br']
    );
    assert.match(user.pass, /^scrypt\$[a-f0-9]+\$[a-f0-9]+$/);

    const report = await request(baseUrl, '/api/admin/financial-report', {
        headers: adminHeaders()
    });
    assert.equal(report.status, 200);
    assert.deepEqual(report.json[1], {
        course: 'Docker',
        revenue: 497,
        students: [{ student: 'Guilherme', paid: 497 }]
    });
});

test('checkout rejects invalid requests without leaving partial records', async (t) => {
    const { app, baseUrl } = await startTestServer(t, { adminToken: ADMIN_TOKEN });
    const invalid = await request(baseUrl, '/api/checkout', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({})
    });
    const missingCourse = await request(baseUrl, '/api/checkout', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            usr: 'Missing course',
            eml: 'missing-course@example.com',
            pwd: 'password',
            c_id: 999,
            card: '4111222233334444'
        })
    });
    const deniedPayment = await request(baseUrl, '/api/checkout', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            usr: 'Denied',
            eml: 'denied@example.com',
            pwd: 'password',
            c_id: 1,
            card: '5111222233334444'
        })
    });
    const missingPassword = await request(baseUrl, '/api/checkout', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            usr: 'No password',
            eml: 'no-password@example.com',
            c_id: 1,
            card: '4111222233334444'
        })
    });

    assert.equal(invalid.status, 400);
    assert.equal(invalid.body, 'Bad Request');
    assert.equal(missingCourse.status, 404);
    assert.equal(missingCourse.body, 'Curso não encontrado');
    assert.equal(deniedPayment.status, 400);
    assert.equal(deniedPayment.body, 'Pagamento recusado');
    assert.equal(missingPassword.status, 400);
    assert.equal(missingPassword.body, 'Bad Request');

    const users = await app.locals.database.get('SELECT COUNT(*) AS count FROM users');
    const enrollments = await app.locals.database.get(
        'SELECT COUNT(*) AS count FROM enrollments'
    );
    const payments = await app.locals.database.get('SELECT COUNT(*) AS count FROM payments');
    const auditLogs = await app.locals.database.get(
        'SELECT COUNT(*) AS count FROM audit_logs'
    );
    assert.equal(users.count, 1);
    assert.equal(enrollments.count, 1);
    assert.equal(payments.count, 1);
    assert.equal(auditLogs.count, 0);
});

test('checkout rolls back the user and enrollment when payment persistence fails', async (t) => {
    const { app, baseUrl } = await startTestServer(t, { adminToken: ADMIN_TOKEN });
    const database = app.locals.database;
    const before = await Promise.all([
        database.get('SELECT COUNT(*) AS count FROM users'),
        database.get('SELECT COUNT(*) AS count FROM enrollments'),
        database.get('SELECT COUNT(*) AS count FROM payments'),
        database.get('SELECT COUNT(*) AS count FROM audit_logs')
    ]);

    await database.run(`
        CREATE TRIGGER reject_test_payment
        BEFORE INSERT ON payments
        BEGIN
            SELECT RAISE(FAIL, 'test payment failure');
        END
    `);

    const output = [];
    const originalError = console.error;
    console.error = (...values) => output.push(values.join(' '));
    let result;
    try {
        result = await request(baseUrl, '/api/checkout', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                usr: 'Rollback',
                eml: 'rollback@example.com',
                pwd: 'password',
                c_id: 2,
                card: '4111222233334444'
            })
        });
    } finally {
        console.error = originalError;
    }

    assert.equal(result.status, 500);
    assert.equal(result.body, 'Erro Pagamento');
    assert.equal(output.join('\n').includes('4111222233334444'), false);
    assert.equal(output.join('\n').includes(ADMIN_TOKEN), false);

    const after = await Promise.all([
        database.get('SELECT COUNT(*) AS count FROM users'),
        database.get('SELECT COUNT(*) AS count FROM enrollments'),
        database.get('SELECT COUNT(*) AS count FROM payments'),
        database.get('SELECT COUNT(*) AS count FROM audit_logs')
    ]);
    assert.deepEqual(after, before);
    await database.run('DROP TRIGGER reject_test_payment');
});

test('user deletion is restricted for enrolled users and reports persistence failures', async (t) => {
    const { app, baseUrl } = await startTestServer(t, { adminToken: ADMIN_TOKEN });
    const headers = adminHeaders();
    const restricted = await request(baseUrl, '/api/users/1', {
        method: 'DELETE',
        headers
    });

    assert.equal(restricted.status, 409);
    assert.equal(restricted.body, 'Usuário possui matrículas e não pode ser deletado');

    const linkedRows = await Promise.all([
        app.locals.database.get('SELECT COUNT(*) AS count FROM users WHERE id = 1'),
        app.locals.database.get('SELECT COUNT(*) AS count FROM enrollments WHERE user_id = 1'),
        app.locals.database.get('SELECT COUNT(*) AS count FROM payments')
    ]);
    assert.deepEqual(linkedRows, [{ count: 1 }, { count: 1 }, { count: 1 }]);

    const insert = await app.locals.database.run(
        'INSERT INTO users (name, email, pass) VALUES (?, ?, NULL)',
        ['Unlinked', 'unlinked@example.com']
    );
    const deleted = await request(baseUrl, `/api/users/${insert.lastID}`, {
        method: 'DELETE',
        headers
    });
    assert.equal(deleted.status, 200);
    assert.equal(
        deleted.body,
        'Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco.'
    );

    const missing = await request(baseUrl, '/api/users/999', {
        method: 'DELETE',
        headers
    });
    assert.equal(missing.status, 404);

    const foreignKeyViolations = await app.locals.database.all('PRAGMA foreign_key_check');
    assert.deepEqual(foreignKeyViolations, []);

    const failingUser = await app.locals.database.run(
        'INSERT INTO users (name, email, pass) VALUES (?, ?, NULL)',
        ['Failure', 'delete-failure@example.com']
    );
    await app.locals.database.run(`
        CREATE TRIGGER reject_test_user_delete
        BEFORE DELETE ON users
        BEGIN
            SELECT RAISE(FAIL, 'test delete failure');
        END
    `);

    const failedDelete = await request(
        baseUrl,
        `/api/users/${failingUser.lastID}`,
        { method: 'DELETE', headers }
    );
    assert.equal(failedDelete.status, 500);
    assert.equal(failedDelete.body, 'Erro DB');

    const stillExists = await app.locals.database.get(
        'SELECT COUNT(*) AS count FROM users WHERE id = ?',
        [failingUser.lastID]
    );
    assert.equal(stillExists.count, 1);
});
