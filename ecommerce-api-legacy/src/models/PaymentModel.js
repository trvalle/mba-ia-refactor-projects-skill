const { getDb, promisifyDb } = require('../database/connection');

class PaymentModel {
    static async create(enrollmentId, amount, status) {
        const db = getDb();
        const pdb = promisifyDb(db);
        const result = await pdb.run(
            "INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)",
            [enrollmentId, amount, status]
        );
        return result.lastID;
    }

    static async findByEnrollmentId(enrollmentId) {
        const db = getDb();
        const pdb = promisifyDb(db);
        return pdb.get(
            "SELECT id, amount, status FROM payments WHERE enrollment_id = ?",
            [enrollmentId]
        );
    }
}

module.exports = PaymentModel;
