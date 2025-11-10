# from fastapi import APIRouter, HTTPException
# from fastapi.responses import FileResponse
# from fastapi.staticfiles import StaticFiles

# from app.core.config import PROJECT_ROOT

# router = APIRouter()

# Path to the built frontend files

# dist_path = PROJECT_ROOT / "frontend" / "dist"

# Mount the dist directory at /notes
# router.mount("/notes", StaticFiles(directory=dist_path, html=True), name="notes")

# # Serve index.html for any subpaths under /notes (Vue Router history mode)
# @router.get("/notes/{full_path:path}")
# async def serve_vue_app(full_path: str):
#     index_file = dist_path / "index.html"
#     if index_file.exists():
#         return FileResponse(index_file)
#     raise HTTPException(
#         status_code=500, detail="Vue build not found. Run 'npm run build' first."
#     )
