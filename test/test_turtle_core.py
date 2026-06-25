import math

import pytest

from miniworlds_turtle import Screen, Turtle, TurtleGraphicsError


pytestmark = pytest.mark.filterwarnings(
    r"ignore:\[world_name\]\.run\(\) was not found:UserWarning"
)


def test_turtle_moves_in_centered_coordinate_system():
    screen = Screen(width=200, height=100)
    turtle = Turtle(screen)

    turtle.forward(30)
    turtle.left(90)
    turtle.forward(20)

    assert turtle.position() == (30, 20)
    assert turtle.heading() == 90
    assert len(screen.world.background.drawing_commands) == 2


def test_penup_moves_without_background_command():
    screen = Screen(width=200, height=100)
    turtle = Turtle(screen)

    turtle.penup()
    turtle.forward(40)

    assert turtle.position() == (40, 0)
    assert screen.world.background.drawing_commands == ()


def test_color_fill_and_dot_are_recorded_on_background():
    screen = Screen(width=200, height=100)
    turtle = Turtle(screen)

    turtle.color("red", "blue")
    turtle.begin_fill()
    for _ in range(3):
        turtle.forward(20)
        turtle.left(120)
    turtle.end_fill()
    turtle.dot(8, "green")

    kinds = [command["kind"] for command in screen.world.background.drawing_commands]
    assert "polygon" in kinds
    assert kinds[-1] == "dot"


def test_undo_restores_position_and_background_commands():
    screen = Screen(width=200, height=100)
    turtle = Turtle(screen)

    turtle.forward(10)
    turtle.forward(20)
    assert math.isclose(turtle.xcor(), 30)
    assert len(screen.world.background.drawing_commands) == 2

    turtle.undo()

    assert math.isclose(turtle.xcor(), 10)
    assert len(screen.world.background.drawing_commands) == 1


def test_clear_removes_only_this_turtles_background_commands():
    screen = Screen(width=200, height=100)
    first = Turtle(screen)
    second = Turtle(screen)

    first.forward(10)
    second.forward(20)

    first.clear()

    assert len(screen.world.background.drawing_commands) == 1
    assert screen.world.background.drawing_commands[0]["owner"] == second._owner


def test_radians_mode_uses_radians_for_movement_and_towards():
    screen = Screen(width=200, height=100)
    turtle = Turtle(screen)

    turtle.radians()
    turtle.left(math.pi / 2)
    turtle.forward(20)

    assert turtle.position() == pytest.approx((0, 20))
    assert turtle.towards(0, 0) == pytest.approx(3 * math.pi / 2)


def test_negative_radius_circle_turns_right():
    turtle = Turtle(Screen())

    turtle.circle(-20, extent=90, steps=12)

    assert turtle.heading() == pytest.approx(270)


def test_reset_restores_default_turtle_state_and_clears_undo_history():
    turtle = Turtle(Screen())
    turtle.color("red", "blue")
    turtle.pensize(5)
    turtle.speed(9)
    turtle.penup()
    turtle.hideturtle()
    turtle.radians()
    turtle.forward(10)

    turtle.reset()

    assert turtle.position() == (0, 0)
    assert turtle.heading() == 0
    assert turtle.isdown()
    assert turtle.isvisible()
    assert turtle.pensize() == 1
    assert turtle.color() == ((0, 0, 0, 255), (0, 0, 0, 255))
    assert turtle.speed() == 3
    assert turtle.undobufferentries() == 0
    assert turtle._degrees == 360


def test_setworldcoordinates_rejects_a_zero_sized_coordinate_system():
    screen = Screen()

    with pytest.raises(TurtleGraphicsError, match="non-zero area"):
        screen.setworldcoordinates(0, 0, 0, 1)
