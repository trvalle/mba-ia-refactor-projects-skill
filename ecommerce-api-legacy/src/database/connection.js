const sqlite3 = require('sqlite3').verbose();
const { promisify } = require('util');

let db = null;

function initializeDb() {
    return new Promise((resolve, reject) => {
        db = new sqlite3.Database(':memory:', (err) => {
            if (err) {
                reject(err);
            } else {
                resolve(db);
            }
        });
    });
}

function getDb() {
    if (!db) {
        throw new Error('Database not initialized. Call initializeDb() first.');
    }
    return db;
}

function promisifyDb(database) {
    return {
        run: (sql, params = []) => {
            return new Promise((resolve, reject) => {
                database.run(sql, params, function(err) {
                    if (err) reject(err);
                    else resolve({ lastID: this.lastID, changes: this.changes });
                });
            });
        },
        get: promisify(database.get.bind(database)),
        all: promisify(database.all.bind(database)),
        serialize: database.serialize.bind(database),
        close: promisify(database.close.bind(database))
    };
}

async function seedDatabase() {
    const db = getDb();
    const pdb = promisifyDb(db);

    return new Promise((resolve, reject) => {
        db.serialize(async () => {
            try {
                await pdb.run("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, pass TEXT)");
                await pdb.run("CREATE TABLE courses (id INTEGER PRIMARY KEY, title TEXT, price REAL, active INTEGER)");
                await pdb.run("CREATE TABLE enrollments (id INTEGER PRIMARY KEY, user_id INTEGER, course_id INTEGER, FOREIGN KEY(user_id) REFERENCES users(id), FOREIGN KEY(course_id) REFERENCES courses(id))");
                await pdb.run("CREATE TABLE payments (id INTEGER PRIMARY KEY, enrollment_id INTEGER, amount REAL, status TEXT, FOREIGN KEY(enrollment_id) REFERENCES enrollments(id))");
                await pdb.run("CREATE TABLE audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME)");

                await pdb.run("INSERT INTO users (name, email, pass) VALUES (?, ?, ?)", ['Leonan', 'leonan@fullcycle.com.br', 'hashed_default_pwd']);
                await pdb.run("INSERT INTO courses (title, price, active) VALUES (?, ?, ?)", ['Clean Architecture', 997.00, 1]);
                await pdb.run("INSERT INTO courses (title, price, active) VALUES (?, ?, ?)", ['Docker', 497.00, 1]);
                await pdb.run("INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)", [1, 1]);
                await pdb.run("INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)", [1, 997.00, 'PAID']);

                resolve();
            } catch (err) {
                reject(err);
            }
        });
    });
}

module.exports = { initializeDb, getDb, promisifyDb, seedDatabase };
