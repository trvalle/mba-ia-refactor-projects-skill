require('dotenv').config();

const config = {
    port: process.env.PORT || 3000,
    nodeEnv: process.env.NODE_ENV || 'development',
    dbUser: process.env.DB_USER || 'admin_master',
    dbPass: process.env.DB_PASS || 'dev-only-insecure-default',
    paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || 'pk_test_dev_key',
    smtpUser: process.env.SMTP_USER || 'dev@example.com'
};

module.exports = { config };
