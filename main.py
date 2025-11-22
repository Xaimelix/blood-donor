from contextlib import contextmanager
from typing import Iterator, Optional

from sqlalchemy.orm import Session  # type: ignore[import]

from data import db_session
from data.donor import Donor
from logging_config import setup_logging, get_logger

setup_logging()
logger = get_logger(__name__)

@contextmanager
def session_scope() -> Iterator[Session]:
    session = db_session.create_session()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def add_or_update_donor(donor_code: str, phone_number: str) -> Donor:
    with session_scope() as session:
        donor = session.query(Donor).filter(Donor.donor_code == donor_code).one_or_none()
        if donor:
            donor.phone_number = phone_number
        else:
            donor = Donor(donor_code=donor_code, phone_number=phone_number)
            session.add(donor)
        session.flush()
        return donor


def find_donor_phone(donor_code: str) -> Optional[str]:
    with session_scope() as session:
        donor = session.query(Donor.phone_number).filter(Donor.donor_code == donor_code).one_or_none()
        return donor[0] if donor else None


class MessageService:
    def send_thank_you(self, phone_number: str, donor_code: str) -> None:
        print(f"Sending SMS to {phone_number}: Ваша кровь под кодом {donor_code} спасла жизнь. Спасибо!")


def handle_barcode_scan(donor_code: str, message_service: MessageService) -> None:
    phone = find_donor_phone(donor_code)
    if not phone:
        print(f"Donor with code {donor_code} not found.")
        return
    message_service.send_thank_you(phone, donor_code)


def init_db(db_path: str = "donors.sqlite") -> None:
    db_session.global_init(db_path)


if __name__ == "__main__":
    init_db()

    # add_or_update_donor("ABC123", "+79871234567")
    # add_or_update_donor("XYZ999", "+79879879879")

    service = MessageService()


    # handle_barcode_scan("ABC123", service)
    # handle_barcode_scan("srongoiiogwer", service)

