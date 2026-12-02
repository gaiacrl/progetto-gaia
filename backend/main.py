# Il punto d'ingresso, come nel corso: da questa cartella
#     fastapi dev main.py
# L'app vera è in app/main.py; qui la rendiamo visibile anche a Vercel.
from app.main import app  # noqa: F401
