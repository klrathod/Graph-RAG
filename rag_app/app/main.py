from fastapi import FastAPI
from fastapi import Response
from app.routes import router

app = FastAPI(title="Graph RAG API")

app.include_router(router)


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
	return Response(status_code=204)


@app.get("/apple-touch-icon.png", include_in_schema=False)
def apple_touch_icon():
	return Response(status_code=204)


@app.get("/apple-touch-icon-precomposed.png", include_in_schema=False)
def apple_touch_icon_precomposed():
	return Response(status_code=204)