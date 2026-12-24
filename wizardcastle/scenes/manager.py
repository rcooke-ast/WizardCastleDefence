"""Switching between screens, and stacking one over another."""

from wizardcastle.canvas import Canvas
from wizardcastle.scenes.base import Scene


class SceneManager:
    """A stack of screens: only the front one reacts and moves."""

    def __init__(self):
        self.stack: list[Scene] = []

    @property
    def top(self) -> Scene | None:
        return self.stack[-1] if self.stack else None

    def switch(self, scene: Scene) -> None:
        """Close every screen and show ``scene`` instead."""
        while self.stack:
            self.stack.pop().exit()
        self.push(scene)

    def push(self, scene: Scene) -> None:
        """Put ``scene`` in front of the current screen."""
        self.stack.append(scene)
        scene.enter()

    def pop(self) -> Scene | None:
        """Close the front screen and go back to the one underneath."""
        if not self.stack:
            return None
        scene = self.stack.pop()
        scene.exit()
        return scene

    def handle_event(self, event) -> None:
        if self.top is not None:
            self.top.handle_event(event)

    def update(self, dt: float) -> None:
        # Screens underneath the front one are paused, so only the front
        # one moves.
        if self.top is not None:
            self.top.update(dt)

    def draw(self, canvas: Canvas) -> None:
        if not self.stack:
            return
        first = len(self.stack) - 1
        while first > 0 and self.stack[first].needs_screen_below:
            first -= 1
        for scene in self.stack[first:]:
            scene.draw(canvas)
