const { promisify } = require('util');
const { randomBytes, scrypt } = require('crypto');

const deriveKey = promisify(scrypt);

class User {
    constructor({ id, name, email, passwordHash }) {
        this.id = id;
        this.name = name;
        this.email = email;
        this.passwordHash = passwordHash;
    }

    static async register({ name, email, password }) {
        const salt = randomBytes(16).toString('hex');
        const key = await deriveKey(password, salt, 64);

        return new User({
            name,
            email,
            passwordHash: `scrypt$${salt}$${key.toString('hex')}`
        });
    }
}

module.exports = User;
