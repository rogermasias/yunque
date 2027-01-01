"""Composition root: the only place that creates and connects the adapters."""

import logging
import os
import sys
from importlib import resources
from pathlib import Path
from typing import Final

import pyxel

from yunque.application.attempt_limiter import AttemptLimiter
from yunque.application.choose_loading_creature import ChooseLoadingCreature
from yunque.application.log_in import LogIn
from yunque.application.translator import Translator
from yunque.infrastructure.argon2_password_hasher import Argon2PasswordHasher
from yunque.infrastructure.builtin_creatures import ANVIL
from yunque.infrastructure.builtin_translations import LANGUAGES, TRANSLATIONS
from yunque.infrastructure.development_account import development_credentials
from yunque.infrastructure.in_memory_creature_catalog import InMemoryCreatureCatalog
from yunque.infrastructure.in_memory_credential_store import InMemoryCredentialStore
from yunque.infrastructure.monotonic_clock import MonotonicClock
from yunque.infrastructure.seeded_random import SeededRandom
from yunque.presentation import layout, texts
from yunque.presentation.app import App
from yunque.presentation.scenes.coming_soon_scene import ComingSoonScene
from yunque.presentation.scenes.error_scene import ErrorScene
from yunque.presentation.scenes.loading_scene import LoadingScene
from yunque.presentation.scenes.log_in_scene import LogInScene
from yunque.presentation.shared.input import read_input
from yunque.presentation.shared.scene import Scene
from yunque.presentation.shared.screen import PyxelScreen

_logger: Final = logging.getLogger(__name__)

# Active language of the game: there is no menu or detection to choose it yet.
LANGUAGE: Final = "es-ES"

# Fixed path inside the package: it never depends on data from the player.
FONT_PATH: Final[Path] = Path(
    str(resources.files("yunque") / "assets" / "fonts" / "PixelMplus10-Regular.ttf")
)


def main() -> None:
    """Open the window, wire the adapters and run the game."""
    logging.basicConfig(level=logging.INFO, stream=sys.stderr)
    pyxel.init(
        layout.SCREEN_WIDTH,
        layout.SCREEN_HEIGHT,
        title=texts.GAME_NAME,
        fps=layout.FPS,
        quit_key=pyxel.KEY_ESCAPE,
    )
    translator = Translator(LANGUAGES, TRANSLATIONS, LANGUAGE)
    error_scene = ErrorScene(translator)
    first_scene = _first_scene(translator, error_scene)
    App(first_scene, PyxelScreen(FONT_PATH), read_input, error_scene).run()


def _first_scene(translator: Translator, error_scene: Scene) -> Scene:
    """Build the loading screen, or the error screen if it cannot be prepared."""
    try:
        catalog = InMemoryCreatureCatalog([ANVIL])
        choose_creature = ChooseLoadingCreature(catalog, SeededRandom(), fallback=ANVIL)
        # One per run: a new log in screen must not restart the wait after failed attempts.
        log_in = _build_log_in()
        return LoadingScene(
            choose_creature,
            MonotonicClock(),
            next_scene=lambda: LogInScene(
                log_in, translator, next_scene=lambda: ComingSoonScene(translator)
            ),
            translator=translator,
        )
    except Exception:
        _logger.exception("Could not prepare the first scene")
        return error_scene


def _build_log_in() -> LogIn:
    """Wire the log in with the development account of the environment, if there is one."""
    hasher = Argon2PasswordHasher()
    credential = development_credentials(os.environ, hasher)
    store = InMemoryCredentialStore([] if credential is None else [credential])
    return LogIn(store, hasher, AttemptLimiter(MonotonicClock()))
