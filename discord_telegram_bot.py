"""Punto de entrada compatible con el comando original del repositorio."""
import uvicorn

if __name__ == "__main__":
    uvicorn.run("app.main:create_app", factory=True, host="127.0.0.1",
                port=8080, access_log=False, proxy_headers=False)
