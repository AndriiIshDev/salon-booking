from fastapi import FastAPI

app = FastAPI(title="Salon Booking")


@app.get("/health")
def health():
    return {"status": "ok"}