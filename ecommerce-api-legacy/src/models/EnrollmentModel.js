const { getDb, promisifyDb } = require('../database/connection');

class EnrollmentModel {
    static async create(userId, courseId) {
        const db = getDb();
        const pdb = promisifyDb(db);
        const result = await pdb.run(
            "INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)",
            [userId, courseId]
        );
        return result.lastID;
    }

    static async findByUserAndCourse(userId, courseId) {
        const db = getDb();
        const pdb = promisifyDb(db);
        return pdb.get(
            "SELECT id FROM enrollments WHERE user_id = ? AND course_id = ?",
            [userId, courseId]
        );
    }
}

module.exports = EnrollmentModel;
