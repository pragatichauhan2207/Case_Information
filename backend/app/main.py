from fastapi import FastAPI

app = FastAPI(title="Case Information")


@app.get("/health")
def health():
    return {"status": "ok"}
