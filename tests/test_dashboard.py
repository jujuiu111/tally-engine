from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_sample_review_and_export():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run()
    assert not app.exception
    assert app.metric[2].value == "8"
    app.button[0].click().run()
    assert "Rules" in app.info[0].value
    for field in app.text_input:
        if field.label in {"Hours", "Reviewer name", "Reason for correction"}:
            field.set_value({"Hours": "4", "Reviewer name": "Demo", "Reason for correction": "Verified hours"}[field.label])
    next(box for box in app.checkbox if box.label == "I approve this correction").check()
    app.run()
    app.button[1].click().run()
    assert not app.exception
    assert app.metric[1].delta == "$-3,600.00"
    assert len(app.get("download_button")) == 2
