function serializeFinancialReport(rows) {
    const report = [];
    let currentCourse;

    for (const row of rows) {
        if (!currentCourse || currentCourse.id !== row.course_id) {
            currentCourse = {
                id: row.course_id,
                response: {
                    course: row.course_title,
                    revenue: 0,
                    students: []
                }
            };
            report.push(currentCourse);
        }

        if (row.enrollment_id !== null) {
            const paid = row.payment_amount === null ? 0 : row.payment_amount;

            if (row.payment_status === 'PAID') {
                currentCourse.response.revenue += row.payment_amount;
            }

            currentCourse.response.students.push({
                student: row.user_name || 'Unknown',
                paid
            });
        }
    }

    return report.map((course) => course.response);
}

module.exports = { serializeFinancialReport };
