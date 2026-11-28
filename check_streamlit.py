from streamlit.testing.v1 import AppTest
app = AppTest.from_file('app.py', default_timeout=240).run()
print('Application exceptions:', len(app.exception), flush=True)
for item in app.exception:
    print('Exception:', item.message, flush=True)
print('Application errors:', len(app.error), flush=True)
for item in app.error:
    print('Error:', item.value, flush=True)
print('Tabs:', len(app.tabs), flush=True)
if app.exception or app.error:
    raise SystemExit(1)
