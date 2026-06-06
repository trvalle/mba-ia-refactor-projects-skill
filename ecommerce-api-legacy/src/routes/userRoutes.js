const express = require('express');
const router = express.Router();
const UserController = require('../controllers/UserController');
const { validateUserId } = require('../middlewares/validators');

router.delete('/:id', validateUserId, async (req, res, next) => {
    try {
        const result = await UserController.deleteUser(req.validatedData.userId);
        res.status(200).json(result);
    } catch (err) {
        next(err);
    }
});

module.exports = router;
