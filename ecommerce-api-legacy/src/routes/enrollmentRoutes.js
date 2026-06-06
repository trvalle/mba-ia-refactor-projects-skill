const express = require('express');
const router = express.Router();
const CheckoutController = require('../controllers/CheckoutController');
const { validateCheckoutBody } = require('../middlewares/validators');

router.post('/', validateCheckoutBody, async (req, res, next) => {
    try {
        const result = await CheckoutController.checkout(
            {
                name: req.validatedData.name,
                email: req.validatedData.email,
                password: req.validatedData.password
            },
            req.validatedData.courseId,
            req.validatedData.creditCard
        );

        res.status(200).json({
            msg: 'Success',
            enrollment_id: result.enrollmentId,
            course_title: result.courseTitle,
            amount: result.amount,
            status: result.status
        });
    } catch (err) {
        next(err);
    }
});

module.exports = router;
