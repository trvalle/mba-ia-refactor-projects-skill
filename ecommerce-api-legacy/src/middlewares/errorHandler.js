function errorHandler(err, req, res, next) {
    const isDev = process.env.NODE_ENV === 'development';

    console.error(`[${new Date().toISOString()}] ERROR:`, err.message);

    const statusCode = err.statusCode || err.status || 500;
    const isClientError = statusCode >= 400 && statusCode < 500;

    const response = {
        error: isClientError ? err.message : 'Internal server error'
    };

    if (isDev) {
        response.details = err.stack;
    }

    res.status(statusCode).json(response);
}

module.exports = errorHandler;
