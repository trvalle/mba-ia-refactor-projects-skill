const UserModel = require('../models/UserModel');

class UserController {
    static async deleteUser(userId) {
        const user = await UserModel.findById(userId);
        if (!user) {
            throw new Error('User not found');
        }

        await UserModel.deleteById(userId);
        return { message: 'User deleted successfully', userId };
    }
}

module.exports = UserController;
