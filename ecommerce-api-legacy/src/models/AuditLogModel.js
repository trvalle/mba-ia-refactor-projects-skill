const { getDb, promisifyDb } = require('../database/connection');

class AuditLogModel {
    static async log(action) {
        const db = getDb();
        const pdb = promisifyDb(db);
        return pdb.run(
            "INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))",
            [action]
        );
    }
}

module.exports = AuditLogModel;
