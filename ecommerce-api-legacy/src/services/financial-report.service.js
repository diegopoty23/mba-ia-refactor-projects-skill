const HttpError = require('../errors/http-error');
const { serializeFinancialReport } = require('../views/financial-report.view');

class FinancialReportService {
    constructor(database, repository) {
        this.database = database;
        this.repository = repository;
    }

    async getReport() {
        try {
            const rows = await this.database.exclusive(
                () => this.repository.findReportRows()
            );
            return serializeFinancialReport(rows);
        } catch {
            throw new HttpError(500, 'Erro DB', 'DATABASE_ERROR');
        }
    }
}

module.exports = FinancialReportService;
