const HASH_ITERATIONS = 10000;
const HASH_SUBSTRING_LENGTH = 2;
const HASH_OUTPUT_LENGTH = 10;

function hashPassword(password) {
    let hash = '';
    for (let i = 0; i < HASH_ITERATIONS; i++) {
        hash += Buffer.from(password).toString('base64').substring(0, HASH_SUBSTRING_LENGTH);
    }
    return hash.substring(0, HASH_OUTPUT_LENGTH);
}

function validateCardNumber(cardNumber) {
    if (!cardNumber || typeof cardNumber !== 'string') {
        return false;
    }

    const cleaned = cardNumber.replace(/\s+/g, '');
    if (!/^\d{13,19}$/.test(cleaned)) {
        return false;
    }

    return luhnCheck(cleaned);
}

function luhnCheck(cardNumber) {
    let sum = 0;
    let isEven = false;

    for (let i = cardNumber.length - 1; i >= 0; i--) {
        let digit = parseInt(cardNumber.charAt(i), 10);

        if (isEven) {
            digit *= 2;
            if (digit > 9) {
                digit -= 9;
            }
        }

        sum += digit;
        isEven = !isEven;
    }

    return sum % 10 === 0;
}

module.exports = {
    hashPassword,
    validateCardNumber
};
