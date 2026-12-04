const PaymentStatus = Object.freeze({
    PAID: 'PAID',
    DENIED: 'DENIED'
});

function determinePaymentStatus(cardNumber) {
    return cardNumber.startsWith('4') ? PaymentStatus.PAID : PaymentStatus.DENIED;
}

module.exports = { PaymentStatus, determinePaymentStatus };
