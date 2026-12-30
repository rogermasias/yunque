"""Loading screen: the game name, a walking creature and the progress of the loading."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass

from yunque.application.choose_loading_creature import ChooseLoadingCreature
from yunque.application.shared.clock import Clock
from yunque.application.shared.loading import Loading, LoadingStep
from yunque.application.translator import TextId, Translator
from yunque.presentation import layout, texts
from yunque.presentation.shared.input import InputState
from yunque.presentation.shared.progress_bar import draw_progress_bar
from yunque.presentation.shared.scene import Scene
from yunque.presentation.shared.screen import Screen
from yunque.presentation.shared.text_layout import draw_centered_text
from yunque.presentation.shared.walker import Walker
from yunque_core.pixel_sprite import PixelSprite


@dataclass(frozen=True)
class _WalkingCreature:
    """Drawing of the chosen creature and the walk that places them."""

    sprite: PixelSprite
    walker: Walker


class LoadingScene:
    """``Scene`` shown while the game loads."""

    def __init__(
        self,
        choose_creature: ChooseLoadingCreature,
        clock: Clock,
        next_scene: Callable[[], Scene],
        translator: Translator,
        min_duration: float = 2.0,
        extra_steps: Sequence[LoadingStep] = (),
    ) -> None:
        """Prepare the loading, without running any step yet.

        Args:
            choose_creature: Use case run by the first loading step.
            clock: Source of time of the loading.
            next_scene: Factory of the scene that follows, called only when the
                player leaves this one.
            translator: Source of the texts in the active language.
            min_duration: Minimum seconds that the loading lasts.
            extra_steps: Steps run after choosing the creature.
        """
        self._choose_creature = choose_creature
        self._next_scene = next_scene
        self._translator = translator
        self._creature: _WalkingCreature | None = None
        first_step = LoadingStep(translator.text(TextId.LOADING_CREATURES), self._load_creature)
        self._loading = Loading((first_step, *extra_steps), min_duration, clock)

    def update(self, input_state: InputState) -> Scene | None:
        """Advance the loading and the walk of the creature by one frame.

        Return the next scene if the loading is over and the player confirms,
        or ``None`` to stay. Confirming earlier is ignored.
        """
        # Read before loading: a creature chosen on this frame does not move yet.
        creature = self._creature
        self._loading.update()
        if creature is not None:
            creature.walker.update()
        if self._loading.finished and input_state.confirm:
            return self._next_scene()
        return None

    def draw(self, screen: Screen) -> None:
        """Draw the game name, the creature, the progress bar and the message.

        The message is the name of the current step or, once the loading is over,
        the prompt to continue. The creature is drawn only after it has been chosen.
        """
        screen.clear(layout.BACKGROUND_COLOR)
        draw_centered_text(
            screen, texts.GAME_NAME, layout.TITLE_Y, layout.SCREEN_WIDTH, layout.TEXT_COLOR
        )
        if self._creature is not None:
            _draw_creature(screen, self._creature)
        draw_progress_bar(
            screen,
            layout.BAR_X,
            layout.BAR_Y,
            layout.BAR_WIDTH,
            layout.BAR_HEIGHT,
            self._loading.progress,
            layout.BAR_FILL_COLOR,
            layout.BAR_BORDER_COLOR,
        )
        step_name = self._loading.current_step_name
        message = (
            self._translator.text(TextId.PRESS_TO_CONTINUE) if step_name is None else step_name
        )
        draw_centered_text(
            screen, message, layout.MESSAGE_Y, layout.SCREEN_WIDTH, layout.TEXT_COLOR
        )

    def _load_creature(self) -> None:
        sprite = self._choose_creature.execute().sprite
        walker = Walker(
            left=layout.WALK_LEFT,
            right=layout.WALK_RIGHT - sprite.width,
            speed=layout.WALK_SPEED,
            frame_count=len(sprite.frames),
            ticks_per_frame=layout.TICKS_PER_FRAME,
        )
        self._creature = _WalkingCreature(sprite, walker)


def _draw_creature(screen: Screen, creature: _WalkingCreature) -> None:
    sprite, walker = creature.sprite, creature.walker
    y = layout.CREATURE_BOTTOM_Y - sprite.height
    screen.sprite(walker.x, y, sprite, walker.frame, walker.facing_left)
