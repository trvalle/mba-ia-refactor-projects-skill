const { getDb, promisifyDb } = require('../database/connection');

class CourseModel {
    static async findAll() {
        const db = getDb();
        const pdb = promisifyDb(db);
        return pdb.all("SELECT id, title, price, active FROM courses WHERE active = 1", []);
    }

    static async findById(id) {
        const db = getDb();
        const pdb = promisifyDb(db);
        return pdb.get("SELECT id, title, price, active FROM courses WHERE id = ? AND active = 1", [id]);
    }

    static async findAllWithStats() {
        const db = getDb();
        const pdb = promisifyDb(db);

        const query = `
            SELECT
                c.id,
                c.title,
                c.price,
                COUNT(DISTINCT e.id) as total_enrollments,
                COUNT(DISTINCT CASE WHEN p.status = 'PAID' THEN p.id END) as paid_enrollments,
                COALESCE(SUM(CASE WHEN p.status = 'PAID' THEN p.amount ELSE 0 END), 0) as total_revenue
            FROM courses c
            LEFT JOIN enrollments e ON e.course_id = c.id
            LEFT JOIN payments p ON p.enrollment_id = e.id
            WHERE c.active = 1
            GROUP BY c.id
        `;
        return pdb.all(query, []);
    }
}

module.exports = CourseModel;
