function validateCheckoutBody(req, res, next) {
    const { usr, eml, c_id, card } = req.body;

    if (!usr || typeof usr !== 'string' || !usr.trim()) {
        return res.status(400).json({ error: 'Field "usr" (username) is required and must be a non-empty string' });
    }

    if (!eml || typeof eml !== 'string' || !eml.trim()) {
        return res.status(400).json({ error: 'Field "eml" (email) is required and must be a non-empty string' });
    }

    if (!emailRegex.test(eml)) {
        return res.status(400).json({ error: 'Field "eml" (email) must be a valid email format' });
    }

    if (c_id === undefined || c_id === null) {
        return res.status(400).json({ error: 'Field "c_id" (course_id) is required' });
    }

    const courseId = parseInt(c_id, 10);
    if (isNaN(courseId) || courseId <= 0) {
        return res.status(400).json({ error: 'Field "c_id" (course_id) must be a positive integer' });
    }

    if (!card || typeof card !== 'string' || !card.trim()) {
        return res.status(400).json({ error: 'Field "card" (credit card) is required' });
    }

    if (card.trim().length < 13 || card.trim().length > 19) {
        return res.status(400).json({ error: 'Credit card number must be between 13 and 19 digits' });
    }

    req.validatedData = {
        name: usr.trim(),
        email: eml.trim(),
        password: req.body.pwd ? req.body.pwd.trim() : undefined,
        courseId,
        creditCard: card.trim()
    };

    next();
}

function validateUserId(req, res, next) {
    const { id } = req.params;
    const userId = parseInt(id, 10);

    if (isNaN(userId) || userId <= 0) {
        return res.status(400).json({ error: 'User ID must be a positive integer' });
    }

    req.validatedData = { userId };
    next();
}

const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

module.exports = {
    validateCheckoutBody,
    validateUserId
};
