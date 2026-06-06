const { getDb, promisifyDb } = require('../database/connection');

class ReportController {
    static async getFinancialReport() {
        const db = getDb();
        const pdb = promisifyDb(db);

        const query = `
            SELECT
                c.id,
                c.title,
                COALESCE(SUM(CASE WHEN p.status = 'PAID' THEN p.amount ELSE 0 END), 0) as revenue,
                json_group_array(
                    json_object(
                        'student', u.name,
                        'paid', COALESCE(p.amount, 0)
                    )
                ) as students_json
            FROM courses c
            LEFT JOIN enrollments e ON e.course_id = c.id
            LEFT JOIN payments p ON p.enrollment_id = e.id
            LEFT JOIN users u ON u.id = e.user_id
            GROUP BY c.id, c.title
        `;

        const rows = await pdb.all(query, []);

        return rows.map(row => ({
            course: row.title,
            revenue: row.revenue,
            students: row.students_json ? JSON.parse(row.students_json) : []
        }));
    }
}

module.exports = ReportController;
