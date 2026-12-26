"""Desktop comparison of a sampled contour and its heat-smoothed path."""

from matplotlib import pyplot as plt
from matplotlib.widgets import Slider

from .heat import diffuse, retention

PAPER = "#f8f6f0"
INK = "#162e3e"
BLUE = "#28769b"
ORANGE = "#ce491f"
MUTED = "#586c73"
TRACK = "#dce3e1"
MODES = (1, 4, 16)


def _closed_xy(points):
    """Include the first point again only for drawing the last line segment."""
    loop = [*points, points[0]]
    return [z.real for z in loop], [z.imag for z in loop]


class HeatView:
    """Compare two paths at a fixed scale and inspect Fourier mode decay."""

    def __init__(self, points: list[complex]):
        """Build the plot, reference amplitudes and diffusion-time slider."""
        self.points = points
        self.figure = fig = plt.figure(figsize=(11, 6.6), facecolor=PAPER)
        fig.text(.055, .917, "Heat on a line", size=24, weight="bold", color=INK)
        fig.text(.057, .865, "Watch the sharp turns soften as heat spreads along the stroke.",
                 size=12, color=MUTED)
        fig.text(.945, .923, f"{len(points):,} SAMPLES", ha="right", size=10,
                 color=MUTED, weight="bold")

        ax = fig.add_axes((.055, .36, .89, .45))
        ax.set_axis_off()
        ax.set_aspect("equal")
        ax.plot(*_closed_xy(points), color=BLUE, lw=1.6, label="Original")
        self.curve, = ax.plot([], [], color=ORANGE, lw=2.7, label="After diffusion")
        center = sum(points) / len(points)
        ax.plot(center.real, center.imag, marker="+", ms=12, mew=2, color=INK,
                linestyle="none", label="Mean position")
        ax.margins(.04)
        fig.legend(loc="center", bbox_to_anchor=(.5, .317), ncols=3, frameon=False,
                   labelcolor=INK, fontsize=11, handlelength=2.6)

        fig.text(.057, .218, "Diffusion time", size=13, color=INK, weight="bold")
        self.slider = Slider(fig.add_axes((.057, .115, .366, .06)), "", 0, .003,
                             valinit=.00020, valfmt="%.5f", valstep=.00001,
                             color=ORANGE, track_color=TRACK, initcolor="none")
        self.slider.valtext.set(color=INK, size=11, family="monospace")
        fig.text(.057, .057, "Drag left to recover the original contour.", color=MUTED, size=10)
        fig.text(.575, .218, "Amplitude remaining", size=13, color=INK, weight="bold")
        meter = fig.add_axes((.575, .044, .37, .152))
        meter.set(xlim=(0, 1), ylim=(-.5, 2.5))
        meter.set_axis_off()
        self.modes = []
        for row, k in enumerate(MODES):
            y = 2 - row
            meter.text(0, y, f"k = {k}", va="center", size=10, color=INK)
            meter.barh(y, .59, height=.28, left=.17, color=TRACK)
            bar, = meter.barh(y, 0, height=.28, left=.17, color=ORANGE)
            label = meter.text(1, y, "", va="center", ha="right", color=INK, size=10)
            self.modes.append((k, bar, label))
        self.slider.on_changed(self.update)
        self.update(self.slider.val)

    def update(self, time: float):
        """Recompute from the original samples so moving backward is reversible."""
        self.curve.set_data(*_closed_xy(diffuse(self.points, time)))
        for k, bar, label in self.modes:
            fraction = retention(k, time)
            bar.set_width(.59 * fraction)
            label.set_text(f"{fraction:.1%}")
        self.figure.canvas.draw_idle()


def show(points: list[complex]):
    """Keep the slider alive while the desktop event loop is running."""
    with plt.rc_context({"toolbar": "None"}):
        view = HeatView(points)
        view.figure.canvas.manager.set_window_title("Fourier Lab")
        plt.show()
