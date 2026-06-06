const express = require('express');
const router = express.Router();

const enrollmentRoutes = require('./enrollmentRoutes');
const reportRoutes = require('./reportRoutes');
const userRoutes = require('./userRoutes');

router.use('/checkout', enrollmentRoutes);
router.use('/admin', reportRoutes);
router.use('/users', userRoutes);

module.exports = router;
