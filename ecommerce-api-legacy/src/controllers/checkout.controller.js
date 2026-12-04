function createCheckoutController(service) {
    return async (req, res, next) => {
        try {
            const result = await service.checkout(req.body);
            res.status(200).json(result);
        } catch (error) {
            next(error);
        }
    };
}

module.exports = createCheckoutController;
