from fastapi import FastAPI

app = FastAPI(title="Unbound Books")


@app.get("/")
def read_root():
    return {"message": "Hello from Unbound Books"}
