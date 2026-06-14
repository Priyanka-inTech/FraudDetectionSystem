from sqlalchemy.orm import Session

from app.database import SessionLocal, Base, engine
from app.utils.logger import logger
from seed_data.verified_numbers import get_verified_numbers_models


def seed_verified_numbers(db: Session) -> None:
    verified_entries = get_verified_numbers_models()

    for entry in verified_entries:
        existing = db.query(type(entry)).filter(type(entry).phone_number == entry.phone_number).first()
        if not existing:
            db.add(entry)
            logger.info("Added verified number: %s (%s)", entry.phone_number, entry.organization_name)

    db.commit()
    logger.info("Seed data completed for verified numbers")


def main():
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created")

    db = SessionLocal()
    try:
        seed_verified_numbers(db)
    finally:
        db.close()
    logger.info("Seeding process completed")


if __name__ == "__main__":
    main()
