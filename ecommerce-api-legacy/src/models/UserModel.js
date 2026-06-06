const { getDb, promisifyDb } = require('../database/connection');

class UserModel {
    static findByEmail(email) {
        const db = getDb();
        const pdb = promisifyDb(db);
        return pdb.get("SELECT id, name, email FROM users WHERE email = ?", [email]);
    }

    static findById(id) {
        const db = getDb();
        const pdb = promisifyDb(db);
        return pdb.get("SELECT id, name, email FROM users WHERE id = ?", [id]);
    }

    static async create(name, email, hashedPassword) {
        const db = getDb();
        const pdb = promisifyDb(db);

        try {
            const result = await pdb.run(
                "INSERT INTO users (name, email, pass) VALUES (?, ?, ?)",
                [name, email, hashedPassword]
            );
            return result.lastID;
        } catch (err) {
            if (err.message.includes('UNIQUE constraint failed')) {
                throw new Error('Email already exists');
            }
            throw err;
        }
    }

    static deleteById(id) {
        const db = getDb();
        const pdb = promisifyDb(db);
        return pdb.run("DELETE FROM users WHERE id = ?", [id]);
    }
}

module.exports = UserModel;
