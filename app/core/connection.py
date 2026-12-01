from datetime import datetime, timezone
import uuid
import logging

logger = logging.getLogger(__name__)


class Attempt:
    def __init__(self, username: str, password: str, time_of_attempt: datetime) -> None:
        self.username = username
        self.password = password
        self.time_of_attempt = time_of_attempt

    def __repr__(self) -> str:
        return f"Attempt(user='{self.username}', pass='{self.password}', time='{self.time_of_attempt}')"


class Connection:
    MAX_FAILED_ATTEMPTS: int = 3
    MAX_LOG_USERNAME_LENGTH: int = 64

    def __init__(
        self,
        lure_name: str,
        lure_type: str,
        address_of_attacker: str,
        port_of_attacker: int,
        max_failed_attempts: int = MAX_FAILED_ATTEMPTS,
    ) -> None:
        self.id = uuid.uuid4().hex
        self.start_time = datetime.now(timezone.utc)
        self.lure_name = lure_name
        self.lure_type = lure_type
        self.address_of_attacker = address_of_attacker
        self.port_of_attacker = port_of_attacker
        self.max_failed_attempts = max_failed_attempts
        self.attempts: list[Attempt] = []
        self._is_active: bool = True
        self.end_time: datetime | None = None
        self.pending_username: str | None = None

    @property
    def is_active(self) -> bool:
        return self._is_active

    @is_active.setter
    def is_active(self, value: bool) -> None:
        raise AttributeError("modifying the is_active attribute is not allowed")

    def add_attempt(self, attempt: Attempt) -> None:
        if not self._is_active:
            logger.debug("Connection already terminated: connection_id=%s", self.id)
            return
        self.attempts.append(attempt)
        safe_username = attempt.username[: self.MAX_LOG_USERNAME_LENGTH]
        logger.info(
            "Attempt added: connection_id=%s, username=%r", self.id, safe_username
        )
        if self.get_attempt_count() >= self.max_failed_attempts:
            self.disconnect()

    def get_attempt_count(self) -> int:
        return len(self.attempts)

    def disconnect(self) -> None:
        if self._is_active:
            self._is_active = False
            self.end_time = datetime.now(timezone.utc)
            logger.warning(
                "Connection terminated: connection_id=%s, attacker=%s, attempts=%d",
                self.id,
                self.address_of_attacker,
                self.get_attempt_count(),
            )
