from app.services.ai.predictor import predict_transcript


def print_prediction(text: str) -> None:
    print("Input:", text)
    result = predict_transcript(text)
    print("Prediction:", result["prediction"])
    print("Fraud Probability:", result["fraud_probability"])
    print("Risk Level:", result["risk_level"])
    print()


def main() -> None:
    print("--- Obvious fraud examples ---")
    print_prediction("Sir please share the OTP sent to your mobile")
    print_prediction("Your bank account will be blocked if you do not provide the OTP now")

    print("--- Obvious legitimate examples ---")
    print_prediction("Hello, I am calling from the delivery service to confirm your package arrival time")
    print_prediction("Good morning, your appointment with the doctor is scheduled for 3 PM")


if __name__ == "__main__":
    main()
