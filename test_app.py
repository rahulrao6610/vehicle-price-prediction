from streamlit.testing.v1 import AppTest
def test_app():
    app=AppTest.from_file("app.py",default_timeout=60).run()
    assert not app.exception and len(app.selectbox)+len(app.number_input)==24
    original=app.title[1].value
    app.number_input(key="horsepower").set_value(190.).run()
    assert not app.exception and app.title[1].value != original
    app.button[0].click().run()
    assert not app.exception and app.title[1].value == original
if __name__=="__main__":
    test_app()
    print("App smoke test passed")
