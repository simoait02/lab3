from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

SERVICE_TITLE = "Currency Converter MCP"
HOST = "0.0.0.0"
PORT = 3336

app = FastAPI(title=SERVICE_TITLE)


class CurrencyRequest(BaseModel):
    amount: float
    from_currency: str = "USD"
    to_currency: str


EXCHANGE_RATES: dict[str, float] = {
    "USD": 1.0,
    "EUR": 0.92,
    "GBP": 0.79,
    "JPY": 149.50,
    "AUD": 1.52,
    "CAD": 1.36,
    "CHF": 0.88,
    "CNY": 7.24,
    "INR": 83.12,
    "MXN": 17.15,
}


def calculate_conversion(amount: float, source_currency: str, target_currency: str) -> dict[str, object]:
    if source_currency not in EXCHANGE_RATES or target_currency not in EXCHANGE_RATES:
        return {"error": "Currency not supported"}

    exchange_rate = EXCHANGE_RATES[target_currency] / EXCHANGE_RATES[source_currency]
    converted_amount = amount * exchange_rate

    return {
        "original_amount": amount,
        "from_currency": source_currency,
        "to_currency": target_currency,
        "converted_amount": round(converted_amount, 2),
        "exchange_rate": round(exchange_rate, 4),
    }


@app.post("/convert")
def convert_currency(request: CurrencyRequest) -> dict[str, object]:
    source_currency = request.from_currency.upper()
    target_currency = request.to_currency.upper()
    return calculate_conversion(request.amount, source_currency, target_currency)


@app.get("/")
def root() -> dict[str, str]:
    return {"service": "Currency Converter", "status": "running"}


if __name__ == "__main__":
    print(f"🚀 Currency Converter running on http://localhost:{PORT}")
    uvicorn.run(app, host=HOST, port=PORT)