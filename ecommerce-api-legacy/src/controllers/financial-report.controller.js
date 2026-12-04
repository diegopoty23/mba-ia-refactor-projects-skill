function createFinancialReportController(service) {
    return async (_req, res, next) => {
        try {
            const report = await service.getReport();
            res.status(200).json(report);
        } catch (error) {
            next(error);
        }
    };
}

module.exports = createFinancialReportController;
