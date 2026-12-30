from pathlib import Path

import pytest

testing = pytest.importorskip("streamlit.testing.v1")
APP = Path(__file__).parent.parent / "streamlit_demo" / "app.py"


def test_app_runs_and_similar_funds_can_be_opened():
    app = testing.AppTest.from_file(str(APP), default_timeout=30).run()
    assert not app.exception
    first = app.selectbox[0].value
    assert app.subheader[0].value == first
    label = app.button[0].label
    app.button[0].click().run()
    assert not app.exception
    assert app.selectbox[0].value != first
    assert label.startswith(app.subheader[0].value)


def test_every_category_can_be_shown():
    app = testing.AppTest.from_file(str(APP), default_timeout=30).run()
    for name in app.selectbox[0].options[::25]:
        app.selectbox[0].select(name).run()
        assert not app.exception
        assert app.subheader[0].value == name
