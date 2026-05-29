from os import getenv

import uvicorn

from app.main import app


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=int(getenv("PORT", "8003")))
