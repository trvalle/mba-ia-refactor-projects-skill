const UserModel = require('../models/UserModel');
const CourseModel = require('../models/CourseModel');
const EnrollmentModel = require('../models/EnrollmentModel');
const PaymentModel = require('../models/PaymentModel');
const AuditLogModel = require('../models/AuditLogModel');
const { hashPassword, validateCardNumber } = require('../utils/crypto');

const VISA_CARD_PREFIX = '4';

class CheckoutController {
    static async checkout(userData, courseId, creditCard) {
        if (!validateCardNumber(creditCard)) {
            throw new Error('Invalid credit card format');
        }

        const course = await CourseModel.findById(courseId);
        if (!course) {
            throw new Error('Course not found');
        }

        let userId = null;
        let user = await UserModel.findByEmail(userData.email);

        if (!user) {
            const hashedPassword = hashPassword(userData.password || 'default-pwd');
            userId = await UserModel.create(userData.name, userData.email, hashedPassword);
        } else {
            userId = user.id;
        }

        const paymentStatus = this.processPayment(creditCard);
        if (paymentStatus === 'DENIED') {
            throw new Error('Payment denied');
        }

        const enrollmentId = await EnrollmentModel.create(userId, courseId);
        await PaymentModel.create(enrollmentId, course.price, paymentStatus);
        await AuditLogModel.log(`Checkout course ${courseId} by user ${userId}`);

        return {
            enrollmentId,
            courseTitle: course.title,
            amount: course.price,
            status: paymentStatus
        };
    }

    static processPayment(creditCard) {
        return creditCard.startsWith(VISA_CARD_PREFIX) ? 'PAID' : 'DENIED';
    }
}

module.exports = CheckoutController;
