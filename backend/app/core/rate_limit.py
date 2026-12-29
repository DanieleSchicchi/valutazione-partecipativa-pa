import time
from collections import defaultdict
from typing import Dict, List
from threading import Lock
from fastapi import HTTPException, status
from app.core.config import settings

class LoginRateLimiter:
    """
    In-memory rate limiter per mitigazione attacchi brute-force su login,
    conforme alle Misure Minime di Sicurezza ICT per le PA (AgID).
    """
    def __init__(self):
        self._failures: Dict[str, List[float]] = defaultdict(list)
        self._lock = Lock()

    def check(self, identifier: str) -> None:
        """
        Verifica se l'identificatore (es. IP o IP+email) ha superato la soglia di tentativi falliti.
        """
        now = time.time()
        window_seconds = settings.LOGIN_RATE_LIMIT_WINDOW_MINUTES * 60

        with self._lock:
            # Pulisci tentativi fuori dalla finestra temporale
            timestamps = [t for t in self._failures[identifier] if now - t < window_seconds]
            self._failures[identifier] = timestamps

            if len(timestamps) >= settings.LOGIN_RATE_LIMIT_ATTEMPTS:
                remaining_wait = int(window_seconds - (now - timestamps[0]))
                minutes_wait = max(1, (remaining_wait + 59) // 60)
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Troppi tentativi di accesso falliti. Per ragioni di sicurezza l'accesso è temporaneamente bloccato. Riprova tra {minutes_wait} minuti."
                )

    def record_failure(self, identifier: str) -> None:
        """
        Registra un tentativo fallito.
        """
        now = time.time()
        with self._lock:
            self._failures[identifier].append(now)

    def record_success(self, identifier: str) -> None:
        """
        Azzera i fallimenti a fronte di un'autenticazione avvenuta con successo.
        """
        with self._lock:
            if identifier in self._failures:
                del self._failures[identifier]

    def reset(self) -> None:
        """Alias di reset_all()"""
        self.reset_all()

    def reset_all(self) -> None:
        """
        Ripristina lo stato (utilizzato nei test).
        """
        with self._lock:
            self._failures.clear()

login_limiter = LoginRateLimiter()
