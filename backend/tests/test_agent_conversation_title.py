from src.agent.application.conversation_title import DEFAULT_TITLE, conversation_title


def test_title_from_first_question():
    assert (
        conversation_title("¿Cuántos clientes activos tenemos?") == "Clientes activos"
    )


def test_title_bounded_and_single_line():
    value = conversation_title("Consulta\n" + "a" * 1200)
    assert len(value) <= 80
    assert "\n" not in value


def test_default_title_is_reserved():
    assert conversation_title(DEFAULT_TITLE) != DEFAULT_TITLE
    assert conversation_title("¿?") == "Consulta empresarial"
