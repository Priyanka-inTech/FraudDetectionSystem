from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config.settings import settings
from app.database import Base
from app.models.reputation_signal import ReputationSignal
from app.services.feedback_service import submit_feedback
from app.services.phone_number_service import get_or_create_phone_number
from app.services.report_service import create_report


def main() -> None:
    engine = create_engine(settings.database_url, connect_args={"check_same_thread": False}, future=True)
    Session = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

    Base.metadata.create_all(bind=engine)

    session = Session()
    try:
        phone_number = get_or_create_phone_number(session, "8888888888")
        session.commit()
        session.refresh(phone_number)

        print("--- Creating reports ---")
        for i in range(1, 4):
            report = create_report(
                session,
                "8888888888",
                f"Test fraud report {i}",
                85.0,
                "OTP Scam",
                ["otp"],
                {"sequence": i},
            )
            session.refresh(phone_number)
            print(
                f"Report {i}: id={report.id}, report_count={phone_number.report_count}, score={phone_number.current_reputation_score}, status={phone_number.status.value}"
            )

        print("--- Applying SAFE feedback ---")
        safe_feedback = submit_feedback(session, report.id, "SAFE")
        session.refresh(phone_number)
        print(
            f"SAFE feedback: score={phone_number.current_reputation_score}, status={phone_number.status.value}"
        )

        print("--- Applying SCAM feedback ---")
        scam_feedback = submit_feedback(session, report.id, "SCAM")
        session.refresh(phone_number)
        print(
            f"SCAM feedback: score={phone_number.current_reputation_score}, status={phone_number.status.value}"
        )

        print("--- Recent reputation signals ---")
        signals = (
            session.query(ReputationSignal)
            .filter(ReputationSignal.phone_number_id == phone_number.id)
            .order_by(ReputationSignal.created_at.desc())
            .all()
        )
        for signal in signals:
            print(signal.signal_type, signal.points_awarded, signal.description)
    finally:
        session.close()


if __name__ == "__main__":
    main()
